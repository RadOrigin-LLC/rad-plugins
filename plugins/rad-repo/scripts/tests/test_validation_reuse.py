"""Reuse only within one validation plan and read exact index content when batching."""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pre_ship
import repo_contract as contract

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory).resolve()
    src = root / "src"
    src.mkdir()
    (root / "other").mkdir()
    instructions = root / "AGENTS.md"
    instructions.write_text("Test: `echo root`")
    (src / "AGENTS.md").write_text("Lint: `echo local`\nTest: `echo root`")
    override = src / "AGENTS.override.md"
    override.write_text("  \n")
    paths = ["src/a", "src/b", "src/missing", "other/c", "src/a"]
    rules = contract.load_contract(root)
    with patch.object(contract, "commands_from_instruction", wraps=contract.commands_from_instruction) as read:
        first = contract.validation_plan(rules, paths)
        assert read.call_count == 2, read.call_args_list
    assert first["commands"] == [{"command": "echo root", "source": "AGENTS.md"},
                                  {"command": "echo local", "source": "src/AGENTS.md"}]
    assert list(first["instruction_map"]) == paths[:-1]
    assert not first["unmatched_paths"]
    override.write_text("Test: `echo fresh`")
    second = contract.validation_plan(rules, paths)
    assert second["commands"][-1] == {"command": "echo fresh", "source": "src/AGENTS.override.md"}
    assert contract.validation_fingerprint(second) != contract.validation_fingerprint(first)
    override.write_text("")
    assert contract.validation_plan(rules, paths) == first
    instructions.write_text("# No commands")
    third = contract.validation_plan(rules, paths)
    assert third["unmatched_paths"] == ["other/c"]
    assert contract.validation_plan(rules, [])["instruction_map"] == {".": ["AGENTS.md"]}
    rules.config["validation"] = {"scopes": {"src": ["echo one"], "other": ["echo two"]}}
    scoped = contract.validation_plan(rules, paths)
    assert not scoped["unmatched_paths"] and scoped["commands"][-1]["command"] == "echo two"
    override.write_text("Test: `echo fresh`")
    assert contract.validation_plan(rules, paths)["commands"][0]["command"] == "echo fresh"

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root)

    git("init", "-q")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "user.name", "Fixture")
    git("config", "core.autocrlf", "false")
    git("add", ".")
    git("commit", "-qm", "Rules")
    blobs = {"src/a": b"\x00\nfake blob 2\nx\x00", "src/b": b"", "src/c d": b"raw\x00\r\nbytes"}
    for name, raw in blobs.items():
        (root / name).write_bytes(raw)
    git("add", "src")
    (src / "a").write_bytes(b"different working copy")
    with pre_ship.staged_reader(root, len(blobs)) as read:
        assert {f: read(f) for f in blobs} == blobs
    with pre_ship.staged_reader(root, 1) as read:
        assert read("src/a") == blobs["src/a"]
    (src / "a").write_bytes(blobs["src/a"])
    # Simulate a changed override after the approval lookup but before either launch.
    for mode in ([], ["--isolated"]):
        approved = contract.validation_fingerprint(
            contract.validation_plan(contract.load_contract(root), list(blobs)))

        def drift(_):
            override.write_text("Test: `echo changed`")
            return {approved}

        def restage(_):
            (src / "a").write_bytes(b"new staged bytes")
            git("add", "src/a")
            return {approved}

        for approvals, expected in [(drift, "plan or approval changed"),
                                     ([{approved}, set()], "plan or approval changed"),
                                     (restage, "checkout changed")]:
            output = io.StringIO()
            with patch.object(pre_ship, "approved_validation_fingerprints", side_effect=approvals), \
                    patch.object(pre_ship, "run_validation") as run, contextlib.redirect_stdout(output), \
                    patch.object(sys, "argv", ["pre_ship.py", str(root), "--json", "--run-validation", *mode]):
                assert pre_ship.main() == 1
                run.assert_not_called()
            assert expected in json.loads(output.getvalue())["findings"][0]["message"], output.getvalue()
            override.write_text("Test: `echo fresh`")
            (src / "a").write_bytes(blobs["src/a"])
            git("add", "src/a")

print("validation reuse, index reads and fresh approval checks passed")
