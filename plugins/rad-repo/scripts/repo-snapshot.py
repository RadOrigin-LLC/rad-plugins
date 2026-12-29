#!/usr/bin/env python3
"""Collect startup and ship evidence in one read-only repository snapshot."""

from __future__ import annotations

import argparse
import json
import re
import runpy
import subprocess
import sys
import time
from pathlib import Path

from repo_contract import load_contract, repository_profile, changes
from repo_context import documents, setup, digest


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
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    metadata: dict[str, str] = {}
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            if ":" in line:
                key, value = line.split(":", 1)
                metadata[key.strip()] = value.strip().strip("\"'")
    return {"exists": True, "hash": digest(path), "metadata": metadata, "lines": len(lines)}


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


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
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
