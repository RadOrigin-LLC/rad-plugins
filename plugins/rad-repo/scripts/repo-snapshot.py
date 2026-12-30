#!/usr/bin/env python3
"""Collect startup and ship evidence in one read-only repository snapshot."""

from __future__ import annotations

import argparse
import hashlib
import os
import json
import re
import runpy
import subprocess
import sys
import time
from pathlib import Path

from repo_contract import load_contract, repository_profile, changes
from repo_context import documents, setup


def run_git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, check=False
    )


def git_state(root):
    top = run_git(root, "rev-parse", "--show-toplevel")
    if top.returncode:
        return {"available": False, "clean": None, "changed_paths": []}
    if Path(top.stdout.strip()).resolve() != root:
        raise ValueError("use repository root: " + top.stdout.strip())
    inventory = changes(root)
    branch = run_git(root, "branch", "--show-current").stdout.strip()
    history = run_git(root, "log", "-5", "--format=%H %s").stdout.splitlines()
    head = history[0].split()[0] if history else None
    upstream = run_git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    common = run_git(root, "rev-parse", "--git-common-dir").stdout.strip()
    return {"available": True, "branch": branch or None, "head": head,
            "upstream": upstream.stdout.strip() if not upstream.returncode else None,
            "common_dir": str((root / common).resolve()), "clean": not inventory["all"],
            "changes": inventory, "changed_paths": inventory["all"], "recent_commits": history}


def handoff_state(root, role):
    path = root / role["path"]
    if not path.is_file():
        return {"exists": False, "metadata": {}, "lines": 0, "hash": "missing"}
    raw = path.read_bytes()
    lines = raw.decode("utf-8-sig", errors="replace").splitlines()
    metadata: dict[str, str] = {}
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            if ":" in line:
                key, value = line.split(":", 1)
                metadata[key.strip()] = value.strip().strip("\"'")
    return {"exists": True, "hash": hashlib.sha256(raw).hexdigest(), "metadata": metadata, "lines": len(lines)}


def snapshot(root: Path) -> dict:
    started = time.perf_counter()
    contract = load_contract(root)
    roles = documents(root)
    git = git_state(root)
    directory = Path(__file__).parent
    before = time.perf_counter()
    scan = runpy.run_path(str(directory / "repo-scan.py"))["scan"](root, False)
    scan_ms = round((time.perf_counter() - before) * 1000)
    before = time.perf_counter()
    freshness = runpy.run_path(str(directory / "doc-freshness.py"))["freshness"](
        root, bool(git.get("head")), git["changed_paths"])
    freshness_ms = round((time.perf_counter() - before) * 1000)
    handoff = handoff_state(root, roles["current_work"])
    meta = handoff["metadata"]
    anchor = meta.get("head", "")
    reasons = []
    if not git.get("branch") or meta.get("branch") != git["branch"]:
        reasons.append("branch_missing_or_changed")
    if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", anchor):
        reasons.append("missing_anchor")
    elif anchor != git.get("head"):
        if run_git(root, "merge-base", "--is-ancestor", anchor, "HEAD").returncode or run_git(
                root, "diff", "--quiet", anchor, "HEAD", "--", ".",
                ":(exclude,literal)" + roles["current_work"]["path"]).returncode:
            reasons.append("base_changed")
    if git["changed_paths"]:
        reasons.append("inspect_local_edits")
    if meta.get("rad_repo_handoff") != "2" or not all(meta.get(k) for k in ("active_task", "next_action")):
        reasons.append("incomplete_handoff")
    if freshness["trust"].get(roles["current_work"]["path"], {}).get("level") != "green":
        reasons.append("check_age")
    handoff["resume"] = "reconcile" if reasons else "ready"
    handoff["reasons"] = reasons
    report = {
        "root": str(root),
        "profile": repository_profile(contract),
        "schema": 1,
        "setup": setup(root, git, roles),
        "git": git,
        "handoff": handoff,
        "repo_scan": scan,
        "freshness": freshness,
    }
    report["timing"] = {
        "repo_scan_ms": scan_ms,
        "freshness_ms": freshness_ms,
        "total_ms": round((time.perf_counter() - started) * 1000),
    }
    return report


def checked_handoff(root, task, paths, saved=None, proof=None):
    """Bind one reviewed note to a quiet local checkout. A match allows readback only."""
    from pre_ship import is_protected_path

    if ((saved is None) == (proof is None) or not task or len(paths) > 4
            or not re.fullmatch(r"[a-f0-9]{64}", saved if saved is not None else proof)):
        raise ValueError("invalid handoff request")
    note = documents(root)["current_work"]["path"]
    names = [note, *sorted(paths)]
    if len(set(names)) != len(names):
        raise ValueError("duplicate path")
    # Check the mapped note before the normal snapshot reads it. Reject aliases and ignored files.
    for name in names:
        path = root / name
        rel = Path(name)
        if (not rel.parts or rel.anchor or rel.as_posix() != name or ":" in name or "\\" in name
                or any(ord(c) < 32 for c in name) or any(p.lower() in (".git", "..") for p in rel.parts)
                or is_protected_path(name, []) or path.resolve(strict=True).parts != path.parts
                or not path.is_file()):
            raise ValueError("unavailable path")
    if sum((root / name).stat().st_size for name in names) > 65536:
        raise ValueError("over read budget")
    index = subprocess.check_output(
        ["git", "--no-optional-locks", "--literal-pathspecs", "ls-files", "--stage",
         "--others", "--exclude-standard", "-z", "--", *names],
        cwd=root, stderr=subprocess.DEVNULL, timeout=5)
    listed = {row.split(b"\t", 1)[-1].decode("utf-8") for row in index.split(b"\0") if row}
    if listed != set(names):
        raise ValueError("unknown or ignored path")

    report = snapshot(root)
    handoff, git = report["handoff"], report["git"]
    if (note != report["setup"]["documents"]["current_work"]["path"]
            or task != handoff["metadata"].get("active_task")
            or not handoff["exists"] or handoff["reasons"] not in ([], ["inspect_local_edits"])
            or (saved is not None and saved != handoff["hash"])):
        raise ValueError("check task and saved handoff")
    changes = git["changes"]
    if changes["conflicts"] or set(changes["all"]) - set(names):
        raise ValueError("check approved paths")
    folder = root.stat()
    if not folder.st_ino:
        raise ValueError("unknown checkout")
    state = ["rad-handoff-v1", str(root), folder.st_dev, folder.st_ino, git["branch"],
             git["head"], task, changes, report["setup"]["config_hash"], report["setup"]["instructions_hash"]]
    remaining = 65536
    for name in names:
        path = root / name
        with path.open("rb") as stream:
            raw = stream.read(remaining + 1)
        remaining -= len(raw)
        if remaining < 0:
            raise ValueError("over read budget")
        digest = hashlib.sha256(raw).hexdigest()
        state.append([name, digest])
        if name == note:
            if digest != handoff["hash"]:
                raise ValueError("handoff changed")
            body = raw.decode("utf-8-sig")

    state.append(hashlib.sha256(index).hexdigest())
    stamp = hashlib.sha256(json.dumps(state, sort_keys=True).encode("utf-8")).hexdigest()
    warnings = handoff["reasons"]
    if proof is None:
        return {"status": "issued", "task": task, "proof": stamp, "paths": sorted(paths),
                "branch": git["branch"], "head": git["head"], "warnings": warnings}
    if proof != stamp:
        raise ValueError("different checkout or work")
    return {"status": "warn" if warnings else "read", "read_only": True, "warnings": warnings,
            "branch": git["branch"], "head": git["head"], "changes": changes["all"],
            "path": note, "handoff": body}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--issue-handoff", metavar="SAVED_HASH", help="prepare a read-only local switch")
    action.add_argument("--verify-handoff", metavar="PROOF", help="show the matched local note only")
    parser.add_argument("--task", help="exact saved active_task for a switch")
    parser.add_argument("--path", action="append", default=[], help="approved relative file, repeat up to four times")
    args = parser.parse_args(argv)
    if args.issue_handoff is not None or args.verify_handoff is not None:
        os.environ["GIT_OPTIONAL_LOCKS"] = "0"
        try:
            root = Path(args.root).resolve(strict=True)
            result = checked_handoff(root, args.task, args.path, args.issue_handoff, args.verify_handoff)
        except (OSError, ValueError, subprocess.SubprocessError):
            print(json.dumps({"status": "stop", "reason": "Reconcile the checkout, task, note and approved files."}))
            return 1
        print(json.dumps(result))
        return 0
    if args.task is not None or args.path:
        parser.error("--task and --path require a handoff action")
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    try:
        report = snapshot(root)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        if args.json:
            print(json.dumps({"root": str(root), "error": str(error)}, indent=2))
        else:
            print(f"ERROR: {error}")
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        state = {True: "clean", False: "dirty", None: "unknown"}[report["git"]["clean"]]
        print(f"{report['git'].get('branch') or '(no branch)'} {state}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
