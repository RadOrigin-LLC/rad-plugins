"""Test setup, adoption, linked worktrees and staged validation in disposable repos."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

scripts = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def start(script, *args, cwd=None):
    return subprocess.Popen([sys.executable, str(scripts / (script + ".py")), str(cwd or root), *args],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def check(script, *args, code=0, cwd=None, data=None):
    p = start(script, *args, "--json", cwd=cwd) if script != "repo-session" else start(script, *args, cwd=cwd)
    out, err = p.communicate(data)
    assert p.returncode == code, (out, err)
    return json.loads(out)


def put(name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf8", newline="\n")


with tempfile.TemporaryDirectory(prefix="RAD work ") as tmp:
    root = Path(tmp).resolve() / "source"
    root.mkdir()
    assert check("repo-snapshot")["setup"]["mode"] == "no_git"
    git("init", "-q", "-b", "main")
    git("config", "user.name", "RAD test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")
    assert check("repo-snapshot")["setup"]["mode"] == "fresh"
    put("AGENTS.md", (scripts.parent / "templates/AGENTS.md").read_text(encoding="utf8"))
    assert check("repo-doctor", code=1)["commands"] == []
    snapshot = check("repo-snapshot")
    assert snapshot["setup"]["mode"] == "managed" and snapshot["repo_scan"]["severity"] == "green"
    (root / "AGENTS.md").unlink()
    for name in ["CLAUDE.md", "GEMINI.md", "docs/runbook.md", "handbook/now.md"]:
        put(name, "See ticket 42\n")
    put("adr/001.md", "Use SQLite for local storage.\n")
    put("app/AGENTS.md", "Test: " + chr(96) + "echo old" + chr(96))
    put("app/AGENTS.override.md", "Test: " + chr(96) + "python -V" + chr(96))
    put("app/file.py", "pass\n")
    assert check("repo-snapshot")["setup"]["mode"] == "existing"
    assert check("repo-doctor", "app/file.py", code=1)["commands"] == [
        {"command": "python -V", "source": "app/AGENTS.override.md"}]
    put(".rad-repo-manager.json", '{"validation":{"commands":["python -V"]}}')
    assert check("repo-snapshot")["setup"]["mode"] == "legacy"
    preview = check("repo-session", "migrate")
    assert not (root / ".rad-repo.json").exists()
    check("repo-session", "migrate", "--expect", preview["source_hash"])
    assert check("repo-session", "migrate")["changes"] == {}
    check("repo-session", "migrate", "--expect", preview["source_hash"], code=1)
    put(".rad-repo.json", json.dumps({"documents": {"current_work": {"path": "handbook/now.md"},
        "decisions": {"path": "adr"}}, "validation": {"commands": ["python -V"]}}))
    put("billing.sql", "example\n")
    git("add", ".")
    git("commit", "-qm", "initial")
    snapshot = check("repo-snapshot")
    assert snapshot["repo_scan"]["severity"] == "green"
    assert "handbook/now.md" in snapshot["freshness"]["trust"]
    assert snapshot["freshness"]["docs"]["adr"]["exists"]
    assert "adr/001.md" in str(check("memory-recall", "SQLite"))
    check("repo-session", "publish", "--expect", snapshot["handoff"]["hash"], data="wrong", code=1)
    assert git("status", "--porcelain") == ""
    put(".rad-repo.json", '{"validation":{"commands":["python -VV"]}}')
    put("docs/handoff.md", "---\nrad_repo_handoff: 2\nbranch: main\nhead: " + git("rev-parse", "HEAD") +
        "\nactive_task: A\nnext_action: review A\n---\n")
    git("add", ".")
    git("commit", "-qm", "managed")
    other = root.parent / "other"
    git("worktree", "add", "-qb", "feature", str(other))
    assert "branch_missing_or_changed" in check("repo-snapshot", cwd=other)["handoff"]["reasons"]
    args = ("claim", "--task", "A", "--owner", "one", "--path", "app")
    processes = [start("repo-session", *args, cwd=d) for d in (root, other)]
    outputs = [p.communicate() for p in processes]
    assert sorted(p.returncode for p in processes) == [0, 1], outputs
    claim = check("repo-session", "list")["claims"][0]
    check("repo-session", "claim", "--owner", "two", "--task", "B", "--path", "app/file.py", code=1)
    check("repo-session", "claim", "--owner", "two", "--task", "C", "--path", "docs", cwd=other)
    check("repo-session", "note", "--owner", "one", "--id", claim["id"], cwd=claim["root"], data="resume A")
    check("repo-session", "release", "--owner", "one", "--id", claim["id"])
    old = check("repo-snapshot")["handoff"]["hash"]
    writers = [start("repo-session", "publish", "--expect", old) for _ in range(2)]
    for i, writer in enumerate(writers):
        try:
            writer.stdin.write(str(i))
            writer.stdin.close()
        except BrokenPipeError:
            pass
    results = [w.wait(timeout=10) for w in writers]
    assert sorted(results) == [0, 1]
    assert (root / "docs/handoff.md").read_text() == str(results.index(0))
    git("add", ".")
    git("commit", "-qm", "handoff")
    check("pre_ship", code=1)
    git("rm", "billing.sql")
    check("repo-doctor", "--staged", "--approve")
    deletion = check("pre_ship", "--run-validation")
    assert deletion["risk"] == "high" and deletion["staged_paths"] == ["billing.sql"]
    put("probe.py", "from pathlib import Path\nassert not Path('untracked.tmp').exists()\n")
    put(".rad-repo.json", '{"validation":{"commands":["python probe.py"]}}')
    git("add", "probe.py", ".rad-repo.json")
    git("commit", "-qm", "probe")
    put("untracked.tmp", "local")
    put("billing.sql", "example\n")
    git("add", "billing.sql")
    check("repo-doctor", "--staged", "--approve")
    assert check("pre_ship", "--run-validation", code=1)["findings"][0]["kind"] == "validation_failed"
    isolated = check("pre_ship", "--run-validation", "--isolated")
    assert isolated["validation_location"] == "index_copy" and isolated["validation"][0]["returncode"] == 0
    (root / "untracked.tmp").unlink()
    git("commit", "-qm", "restore billing")
    git("rm", "billing.sql")
    put("app/file.py", "new\n")
    put("new.py", "pass\n")
    report = check("repo-doctor", code=1)
    assert set(report["paths"]) == {"billing.sql", "new.py", "app/file.py"}
    assert check("pre_ship", "--run-validation", code=1)["validation"] == []
    check("repo-doctor", "app/file.py", "--approve", cwd=other)
    check("repo-doctor", "--staged", "--approve", "--expect", "wrong", code=1)
    assert check("repo-doctor", "--staged")["validation_trusted"]
    put("app/file.py", "pass\n")
    git("add", "new.py")
    git("commit", "-qm", "second baseline")
    git("mv", "new.py", "billing.sql")
    moved = check("pre_ship")
    assert moved["risk"] == "high" and set(moved["staged_paths"]) == {"new.py", "billing.sql"}
    approval = check("repo-doctor", "--staged")["validation_fingerprint"]
    assert not check("repo-doctor", "--staged", "--revoke", approval, code=1)["validation_trusted"]
print("RAD workflow regressions passed")
