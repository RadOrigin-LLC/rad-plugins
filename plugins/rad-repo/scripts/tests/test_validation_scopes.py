#!/usr/bin/env python3
"""Check real path spellings, coverage and the approval boundary for staged checks."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from repo_contract import RepositoryContract, validation_fingerprint, validation_plan


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory).resolve()
    config = root / ".rad-repo.json"
    (root / "Src").mkdir()
    (root / "docs").mkdir()
    (root / "Src/app.py").touch()

    def plan(scope, paths, commands=None, scoped=None):
        validation = {
            "commands": [] if commands is None else commands,
            "scopes": {scope: ["echo scoped"] if scoped is None else scoped},
        }
        return validation_plan(RepositoryContract(root, {"validation": validation}, config), paths)

    paths = ["Src/app.py", "SrcSibling/app.py", "Src/removed.py", "docs/index.md"]
    for spelling in ("Src", "./Src/", "docs/../Src", str(root / "Src")):
        result = plan(spelling, paths)
        assert result["unmatched_paths"] == [paths[1], paths[3]], result
        assert result["commands"] == [
            {"command": "echo scoped", "source": f".rad-repo.json#validation.scopes.{spelling}"}
        ], result
    assert not plan(".", paths)["unmatched_paths"]
    assert not plan("Src", [str(root / "Src/app.py"), "docs/../Src/app.py"])["unmatched_paths"]
    assert plan("docs", ["docs/../Src/app.py"])["unmatched_paths"] == ["docs/../Src/app.py"]
    assert plan("Src/app.py", paths)["unmatched_paths"] == paths[1:]
    assert plan("Src", paths, scoped=[])["unmatched_paths"] == paths
    assert plan("Src", paths, scoped=["  echo ok  "])["commands"][0]["command"] == "  echo ok  "
    assert validation_fingerprint(plan("Src", paths)) != validation_fingerprint(plan("./Src", paths))

    # Ask the filesystem whether these spellings actually refer to one directory.
    (root / "src").mkdir(exist_ok=True)
    if sys.platform == "win32" and (root / "src").samefile(root / "Src"):
        assert not plan("src", ["Src/app.py"])["unmatched_paths"]
        assert not plan("Src", ["src/app.py"])["unmatched_paths"]
        assert not plan("src/APP.py", ["Src/app.py"])["unmatched_paths"]
    else:
        assert plan("src", ["Src/app.py"])["unmatched_paths"] == ["Src/app.py"]
        assert not plan("src", ["src/app.py"])["unmatched_paths"]

    if sys.platform == "win32":
        import ctypes
        long_name = root / "LongFolderName"
        long_name.mkdir()
        short = ctypes.create_unicode_buffer(32768)
        if ctypes.windll.kernel32.GetShortPathNameW(str(long_name), short, len(short)):
            short_name = Path(short.value).name
            assert not plan(short_name, ["LongFolderName/gone.py"])["unmatched_paths"]
            assert not plan("LongFolderName", [short_name + "/gone.py"])["unmatched_paths"]

    link = root / "alias"
    try:
        link.symlink_to(root, target_is_directory=True)
    except OSError:
        pass  # Creating links can require Windows developer mode.
    else:
        assert plan("alias", ["alias", "Src/app.py"])["unmatched_paths"] == ["Src/app.py"]

    for bad in ("", " \t", "\u2003", None, 0):
        for at_root in (True, False):
            try:
                plan("docs", ["Src/app.py"], ["echo ok", bad] if at_root else [],
                     [] if at_root else [bad])
            except ValueError as error:
                key = "validation.commands" if at_root else "validation.scopes.docs"
                assert key in str(error), error
            else:
                raise AssertionError(f"accepted a bad command {bad!r}")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    def check(script, *args):
        proc = subprocess.run([sys.executable, str(SCRIPTS / script), str(root), "--json", *args],
                              capture_output=True, text=True)
        return proc.returncode, json.loads(proc.stdout)

    git("init", "-q")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    config.write_text(json.dumps({"validation": {
        "commands": ["echo root"], "scopes": {"docs/../Src": ["echo scoped"]}
    }}), encoding="utf-8")
    git("add", ".rad-repo.json")
    git("commit", "-qm", "Validation fixture")
    git("add", "Src/app.py")
    doctor = "repo-doctor.py"
    code, preview = check(doctor, "--staged")
    assert code == 1 and preview["approval_required"], preview
    assert [item["command"] for item in preview["commands"]] == ["echo root", "echo scoped"]
    old = validation_fingerprint(plan("docs", ["Src/app.py"], ["echo root"]))
    git("config", "--local", "rad-repo.approvedValidationSha", old)
    code, stale = check(doctor, "--staged", "--approve", "--expect", old)
    assert code == 1 and "command set changed" in stale["error"], stale
    code, gate = check("pre_ship.py", "--run-validation")
    assert code == 1 and not gate["validation"] and gate["findings"][0]["kind"] == "validation_untrusted", gate
    code, approved = check(doctor, "--staged", "--approve", "--expect", preview["validation_fingerprint"])
    assert code == 0 and approved["ready"], approved
    code, gate = check("pre_ship.py", "--run-validation")
    assert code == 0 and [v["command"] for v in gate["validation"]] == ["echo root", "echo scoped"], gate

print("validation scope regression tests passed")
