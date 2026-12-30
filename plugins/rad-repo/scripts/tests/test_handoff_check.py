"""A provider switch is a bounded, read-only comparison against the saved note."""
import hashlib
import json
import subprocess
import runpy
from unittest.mock import patch
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "repo-snapshot.py"

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory).resolve()
    mapped = "notes/now.md"
    note = root / mapped
    note.parent.mkdir()
    file = root / "local.txt"

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root).decode().strip()

    def check(status, *args):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(root), "--task", "T-1", *args],
                                capture_output=True, text=True)
        data = json.loads(result.stdout)
        assert data["status"] == status and result.returncode == int(status == "stop"), data
        assert not result.stderr and json.dumps(str(root))[1:-1] not in result.stdout
        if status in ("read", "warn"):
            assert data["read_only"] and data["path"] == mapped
            assert "useful error" in data["handoff"]
            assert data["branch"] == "main" and data["head"] == git("rev-parse", "HEAD") != head
        else:
            assert "handoff" not in data and "useful error" not in result.stdout
        return data

    git("init", "-q", "-b", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "test@example.invalid")
    (root / ".rad-repo.json").write_text(json.dumps({
        "documents": {"current_work": {"path": mapped, "access": "read"}}}))
    note.write_text("Seed")
    file.write_bytes(b"initial")
    git("add", ".")
    git("commit", "-qm", "Seed")
    head = git("rev-parse", "HEAD")
    note.write_bytes((f"---\nrad_repo_handoff: 2\nbranch: main\nhead: {head}\nactive_task: T-1\n"
                      "next_action: wait\n---\nRead only. First useful error.\n").encode("utf-8-sig"))
    git("add", mapped)
    git("commit", "-qm", "Saved note")
    saved = hashlib.sha256(note.read_bytes()).hexdigest()
    sent = check("issued", "--issue-handoff", saved)
    key = ["--verify-handoff", sent["proof"]]
    assert check("read", *key)["warnings"] == []
    check("stop", "--issue-handoff", "0" * 64)
    check("stop", *key, "--path", "../outside")
    file.write_bytes(b"changed")
    check("stop", *key)
    git("add", "local.txt")
    file.write_bytes(b"working")
    approved = ["--path", "local.txt"]
    sent = check("issued", "--issue-handoff", saved, *approved)
    key = ["--verify-handoff", sent["proof"], *approved]
    assert check("warn", *key)["warnings"] == ["inspect_local_edits"]
    file.write_bytes(b"another")
    git("add", "local.txt")
    file.write_bytes(b"working")
    check("stop", *key)
    file.write_bytes(b"x" * 65537)
    check("stop", "--issue-handoff", saved, *approved)
    assert hashlib.sha256(note.read_bytes()).hexdigest() == saved

    sys.path.insert(0, str(SCRIPT.parent))
    checked = runpy.run_path(str(SCRIPT))["checked_handoff"]
    (root / ".git/info/exclude").write_text("ignored.txt\n")
    ignored = root / "ignored.txt"
    ignored.write_bytes(b"ignored")

    def reject_before_read(name, paths):
        original = Path.open

        def observe(path, *args, **kwargs):
            assert path != name, "opened a disallowed file"
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", observe):
            try:
                checked(root, "T-1", paths, saved=saved)
            except ValueError:
                return
        raise AssertionError("accepted an unsupported file")

    reject_before_read(ignored, ["ignored.txt"])
    note.write_bytes(b"x" * 65537)
    reject_before_read(note, [])

print("checked handoff tests passed")
