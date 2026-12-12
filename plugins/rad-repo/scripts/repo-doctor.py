#!/usr/bin/env python3
"""Explain the RAD Repo contract, local command trust, and packaged resources."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

from repo_contract import (
    approve_validation_fingerprint,
    approved_validation_fingerprints, APPROVAL_KEY, changes,
    load_contract,
    validation_fingerprint,
    validation_plan,
)

DOC_MODEL_VERSION = "1"
VERSION_RE = re.compile(r"rad-repo-doc-model:\s*([0-9]+)")
REQUIRED_RESOURCES = (
    "references/shelf-spec.md",
    "scripts/code-hotspots.py",
    "scripts/memory-recall.py",
    "scripts/pre_ship.py",
    "scripts/repo-snapshot.py",
    "scripts/repo-doctor.py",
    "scripts/repo_contract.py",
    "scripts/repo_context.py",
    "scripts/repo-session.py",
    "scripts/doc-freshness.py",
    "scripts/repo-scan.py",
    "skills/verify-release/SKILL.md",
    "templates/AGENTS.md",
    "templates/doc-model-block.md",
    "templates/handoff.md",
    "skills/adopt/SKILL.md",
    "skills/repo-align/SKILL.md",
    "skills/repo-init/SKILL.md",
    "skills/startup/SKILL.md",
    "skills/wrapup/SKILL.md",
    "skills/ship/SKILL.md",
    "skills/doctor/SKILL.md",
    "skills/complexity-audit/SKILL.md",
    "skills/recall/SKILL.md",
)


def doc_model_state(root: Path) -> dict:
    path = root / "AGENTS.md"
    if not path.is_file():
        return {"status": "missing", "expected": DOC_MODEL_VERSION, "found": None}
    match = VERSION_RE.search(path.read_text(encoding="utf-8", errors="replace"))
    found = match.group(1) if match else None
    status = "current" if found == DOC_MODEL_VERSION else "legacy"
    return {"status": status, "expected": DOC_MODEL_VERSION, "found": found}


def resource_state() -> dict:
    plugin_root = Path(__file__).resolve().parent.parent
    missing = [relative for relative in REQUIRED_RESOURCES if not (plugin_root / relative).is_file()]
    return {"plugin_root": str(plugin_root), "missing": missing, "ok": not missing}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--staged", action="store_true")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--approve", action="store_true")
    action.add_argument("--revoke")
    parser.add_argument("--expect", help="Fail if the reviewed fingerprint changed")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        contract = load_contract(root, args.config)
        inventory = changes(root)
        scope = "staged" if args.staged else "all"
        paths = args.paths or inventory[scope] or ["."]
        if args.staged and (args.paths or not inventory["staged"]):
            raise ValueError("staged scope requires staged changes and no explicit targets")
        plan = validation_plan(contract, paths)
        fingerprint = validation_fingerprint(plan)
        missing_validation = (
            not plan["allow_empty"]
            and (not plan["commands"] or bool(plan["unmatched_paths"]))
        )
        if args.expect and args.expect != fingerprint:
            raise ValueError("reviewed command set changed")
        if args.revoke:
            if args.revoke not in approved_validation_fingerprints(root):
                raise ValueError("unknown fingerprint")
            subprocess.run(["git", "config", "--local", "--fixed-value", "--unset-all",
                            APPROVAL_KEY, args.revoke], cwd=root, check=True)
        if args.approve:
            if missing_validation:
                raise ValueError("no validation commands were found and allow_empty is false")
            if plan["commands"]:
                approve_validation_fingerprint(root, fingerprint)
        approved = approved_validation_fingerprints(root)
        trusted = (
            not plan["commands"] and plan["allow_empty"]
        ) or (
            bool(plan["commands"]) and fingerprint in approved
        )
        resources = resource_state()
        report = {
            "root": str(root),
            "scope": "explicit" if args.paths else scope,
            "changes": inventory,
            "approvals": sorted(approved),
            "paths": paths,
            "profile": plan["profile"],
            "instruction_map": plan["instruction_map"],
            "commands": plan["commands"],
            "allow_empty": plan["allow_empty"],
            "unmatched_paths": plan["unmatched_paths"],
            "validation_missing": missing_validation,
            "validation_fingerprint": fingerprint,
            "validation_trusted": trusted,
            "approval_required": bool(plan["commands"]) and not trusted,
            "doc_model": doc_model_state(root),
            "resources": resources,
            "ready": resources["ok"] and not missing_validation and trusted,
        }
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        report = {"root": str(root), "error": str(error), "ready": False}

    if args.json:
        print(json.dumps(report, indent=2))
    elif "error" in report:
        print(f"ERROR: {report['error']}")
    else:
        print(f"Profile: {report['profile']}")
        for entry in report["commands"]:
            print(f"Validate: {entry['command']} [{entry['source']}]")
        if report["unmatched_paths"]:
            print(f"BLOCK: unmatched changed paths: {', '.join(report['unmatched_paths'])}")
        elif report["validation_missing"]:
            print("BLOCK: no validation commands were found and allow_empty is false")
        elif report["approval_required"]:
            print("APPROVAL NEEDED: review the commands, then rerun with --approve")
        else:
            print("Validation trust: ready")
        print(f"Doc model: {report['doc_model']['status']}")
        print(f"Resources: {'ready' if report['resources']['ok'] else 'missing files'}")
    return 0 if report.get("ready") else 1


if __name__ == "__main__":
    raise SystemExit(main())
