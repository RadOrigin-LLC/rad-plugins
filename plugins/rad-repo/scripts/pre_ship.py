#!/usr/bin/env python3
"""Inspect staged changes and optionally run the repository validation contract."""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

from repo_contract import (
    all_instruction_files,
    approved_validation_fingerprints, changes,
    load_contract,
    validation_fingerprint,
    validation_plan,
)

DEFAULT_LARGE_FILE_BYTES = 5 * 1024 * 1024
DEFAULT_GENERATED_DIRS = {".next", "build", "coverage", "dist", "node_modules", "target", "vendor"}
PROTECTED_NAMES = {"credentials.json", "id_dsa", "id_ed25519", "id_rsa", "service-account.json", "secrets.json"}
PROTECTED_SUFFIXES = {".key", ".p12", ".pem", ".pfx"}
SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"),
    re.compile(rb"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(rb"\bgh[pousr]_[A-Za-z0-9_]{30,}\b"),
    re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
)
DOC_SUFFIXES = {".md", ".mdx", ".rst", ".txt"}
HIGH_RISK_PATTERNS = (
    ".github/workflows/*", "*auth*", "*billing*", "*payment*", "*stripe*", "*migration*", "*.sql",
    "*install*", "*updater*", "*deploy*", "*dockerfile*", "*docker-compose*",
)


def run_git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, check=check
    )


def checkout_state(root: Path) -> tuple[dict, dict]:
    # Only write-tree can update the index. Never run validation commands in parallel.
    with ThreadPoolExecutor(max_workers=2) as pool:
        head = pool.submit(run_git, root, "rev-parse", "--verify", "HEAD", check=False)
        inventory = pool.submit(changes, root)
        tree = run_git(root, "write-tree").stdout.decode().strip()
    return {"base": head.result().stdout.decode().strip() or None, "tree": tree}, inventory.result()


@contextmanager
def staged_reader(root: Path, count: int):
    """Read one index blob at a time. Never feed line breaks to Git's batch protocol."""
    def single(path):
        return run_git(root, "cat-file", "blob", f":0:{path}").stdout

    if count < 2:
        yield single
        return

    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=root,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as git:
        def read(path):
            if "\n" in path or "\r" in path:
                return single(path)
            git.stdin.write(f":0:{path}\n".encode("utf-8"))
            git.stdin.flush()
            header = git.stdout.readline()
            match = re.fullmatch(rb"[0-9a-f]+ blob ([0-9]+)\n", header)
            if not match:
                raise ValueError(f"cannot verify staged blob: {path}")
            size = int(match.group(1))
            data = git.stdout.read(size)
            if len(data) != size or git.stdout.read(1) != b"\n":
                raise ValueError(f"incomplete staged blob: {path}")
            return data

        yield read
        git.stdin.close()
        if git.wait():
            raise ValueError("Git failed to read staged content")


def dirty_contract_files(root: Path, inventory: dict) -> list[str]:
    # The same porcelain inventory already includes individual untracked files.
    candidates = inventory["unstaged"] + inventory["untracked"]
    if not candidates:
        return []
    paths = {path.relative_to(root).as_posix() for path in all_instruction_files(root)}
    if (root / ".rad-repo.json").exists():
        paths.add(".rad-repo.json")
    return sorted(paths.intersection(candidates))


def is_protected_path(path: str, allowed_patterns: list[str]) -> bool:
    normalized = Path(path).as_posix()
    if any(fnmatch.fnmatch(normalized, pattern) for pattern in allowed_patterns):
        return False
    name = Path(normalized).name.lower()
    if name == ".env.example" or name.startswith(".env.example."):
        return False
    return (
        name == ".env"
        or name.startswith(".env.")
        or name in PROTECTED_NAMES
        or Path(name).suffix in PROTECTED_SUFFIXES
    )


def scan_staged(root: Path, config: dict, inventory: dict, allow_contract_change: bool = False) -> tuple[list[str], list[dict]]:
    shipping = config.get("shipping", {})
    if not isinstance(shipping, dict):
        raise ValueError("shipping config must be an object")
    large_limit = shipping.get("large_file_bytes", DEFAULT_LARGE_FILE_BYTES)
    if not isinstance(large_limit, int) or large_limit < 1:
        raise ValueError("shipping.large_file_bytes must be a positive integer")
    generated_config = shipping.get("generated_dirs", sorted(DEFAULT_GENERATED_DIRS))
    if not isinstance(generated_config, list) or not all(isinstance(item, str) for item in generated_config):
        raise ValueError("shipping.generated_dirs must be a list of strings")
    generated_dirs = set(generated_config)
    allowed_patterns = shipping.get("allow_protected_paths", [".env.example", ".env.example.*"])
    if not isinstance(allowed_patterns, list) or not all(isinstance(item, str) for item in allowed_patterns):
        raise ValueError("shipping.allow_protected_paths must be a list of strings")

    paths = inventory["staged"]
    findings: list[dict] = []
    with staged_reader(root, len(paths)) as read_blob:
        for path in paths:
            if not allow_contract_change and (Path(path).name in {"AGENTS.md", "AGENTS.override.md"} or path == ".rad-repo.json"):
                findings.append({
                    "kind": "contract_change", "path": path,
                    "message": "repository contract changed; review it and rerun with --allow-contract-change",
                })
                continue
            if path in inventory["deleted"]:
                continue
            if is_protected_path(path, allowed_patterns):
                findings.append({"kind": "protected_path", "path": path, "message": "protected credential path is staged"})
                continue
            if any(part in generated_dirs for part in Path(path).parts[:-1]):
                findings.append({"kind": "generated_output", "path": path, "message": "generated or dependency output is staged"})

            content = read_blob(path)
            if len(content) > large_limit:
                findings.append({
                    "kind": "large_file", "path": path,
                    "message": f"staged blob is {len(content)} bytes; limit is {large_limit}",
                })
            if len(content) <= 1024 * 1024 and any(pattern.search(content) for pattern in SECRET_PATTERNS):
                findings.append({"kind": "secret_content", "path": path, "message": "high-confidence secret material detected"})
    return paths, findings


def risk_level(paths: list[str], config: dict) -> str:
    """Set review depth from the changed paths: low (docs only), normal, or high."""
    extra = config.get("shipping", {}).get("high_risk_paths", [])
    if not isinstance(extra, list) or not all(isinstance(item, str) for item in extra):
        raise ValueError("shipping.high_risk_paths must be a list of strings")
    lowered = [path.lower() for path in paths]
    if any(fnmatch.fnmatch(path, pattern.lower()) for path in lowered for pattern in extra):
        return "high"
    code_paths = [path for path in lowered if Path(path).suffix not in DOC_SUFFIXES]
    if not code_paths:
        return "low"
    if any(fnmatch.fnmatch(path, pattern) for path in code_paths for pattern in HIGH_RISK_PATTERNS):
        return "high"
    return "normal"


def run_validation(root: Path, commands: list[str]) -> list[dict]:
    results: list[dict] = []
    for command in commands:
        started = time.perf_counter()
        completed = subprocess.run(command, cwd=root, shell=True, capture_output=True, text=True)
        duration_ms = round((time.perf_counter() - started) * 1000)
        output = (completed.stdout or "") + (completed.stderr or "")
        results.append({
            "command": command,
            "returncode": completed.returncode,
            "duration_ms": duration_ms,
            "output_redacted": bool(output),
        })
        if completed.returncode != 0:
            break
    return results


def main() -> int:
    started = time.perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--run-validation", action="store_true")
    parser.add_argument("--isolated", action="store_true", help="validate a temporary checkout of the index")
    parser.add_argument("--allow-contract-change", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        if (root / ".rad-repo-manager.json").exists() and not (root / ".rad-repo.json").exists():
            raise ValueError("review legacy config with repo-session.py migrate before shipping")
        contract = load_contract(root, args.config)
        proof, inventory = checkout_state(root)
        paths, findings = scan_staged(root, contract.config, inventory, args.allow_contract_change)
        if not paths:
            findings.append({"kind": "empty", "path": None, "message": "nothing staged"})
        if inventory["unstaged"] or inventory["conflicts"]:
            findings.append({"kind": "mixed_checkout", "path": None,
                             "message": "unstaged tracked differences or conflicts, validation withheld"})
        for path in dirty_contract_files(root, inventory):
            findings.append({
                "kind": "contract_dirty",
                "path": path,
                "message": "repository contract has unstaged changes; stage and review it or restore it",
            })
        diff_check = run_git(root, "diff", "--cached", "--check", check=False)
        if diff_check.returncode:
            findings.append({
                "kind": "diff_check", "path": None,
                "message": diff_check.stdout.decode("utf-8", errors="replace").strip(),
            })
        commands: list[str] = []
        validation: list[dict] = []
        validation_contract: dict = {}
        if args.run_validation and not findings:
            plan = validation_plan(contract, paths)
            commands = [entry["command"] for entry in plan["commands"]]
            fingerprint = validation_fingerprint(plan)
            trusted = fingerprint in approved_validation_fingerprints(root)
            validation_contract = {
                "commands": plan["commands"],
                "allow_empty": plan["allow_empty"],
                "unmatched_paths": plan["unmatched_paths"],
                "fingerprint": fingerprint,
                "trusted": (not commands and plan["allow_empty"]) or trusted,
            }
            if plan["unmatched_paths"] and not plan["allow_empty"]:
                findings.append({
                    "kind": "validation_missing", "path": None,
                    "message": "no validation command matched changed paths: " + ", ".join(plan["unmatched_paths"]),
                })
            elif not commands and not plan["allow_empty"]:
                findings.append({
                    "kind": "validation_missing", "path": None,
                    "message": "no validation commands were found; run repo-doctor.py for path-by-path details",
                })
            elif commands and not trusted:
                findings.append({
                    "kind": "validation_untrusted", "path": None,
                    "message": "validation commands are not approved in this clone; review repo-doctor.py output and approve the exact command set",
                })
            elif commands:
                def checked_run(directory):
                    # A plan may reuse lookups. Compare fresh sources and coverage before execution.
                    fresh = validation_plan(load_contract(root, args.config), paths)
                    if fresh != plan or fingerprint not in approved_validation_fingerprints(root):
                        raise ValueError("validation plan or approval changed during review")
                    if checkout_state(root) != (proof, inventory):
                        raise ValueError("checkout changed before validation")
                    return run_validation(directory, commands)

                if args.isolated:
                    with tempfile.TemporaryDirectory(prefix="rad-index-") as directory:
                        prefix = Path(directory).as_posix() + "/"
                        run_git(root, "checkout-index", "--all", "--ignore-skip-worktree-bits", "--prefix=" + prefix)
                        validation = checked_run(Path(directory))
                else:
                    validation = checked_run(root)
        failed = next((item for item in validation if item["returncode"] != 0), None)
        if failed:
            findings.append({
                "kind": "validation_failed", "path": None,
                "message": f"command failed: {failed['command']}",
            })
        if not findings and checkout_state(root) != (proof, inventory):
            findings.append({"kind": "changed", "path": None,
                             "message": "checkout changed during review, repeat validation"})
        report = {
            "evidence": proof,
            "validation_location": "index_copy" if args.isolated else "working_tree",
            "changes": inventory,
            "staged_paths": paths,
            "risk": risk_level(paths, contract.config),
            "findings": findings,
            "validation": validation,
            "validation_contract": validation_contract,
            "blocking": bool(findings),
        }
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        report = {"staged_paths": [], "risk": None, "findings": [{"kind": "gate_error", "path": None, "message": str(error)}], "validation": [], "validation_contract": {}, "blocking": True}

    report["timing"] = {
        "validation_ms": sum(item.get("duration_ms", 0) for item in report["validation"]),
        "total_ms": round((time.perf_counter() - started) * 1000),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for finding in report["findings"]:
            location = f" {finding['path']}" if finding.get("path") else ""
            print(f"BLOCK {finding['kind']}:{location} — {finding['message']}")
        for result in report["validation"]:
            output_state = "validation output redacted" if result["output_redacted"] else "no validation output"
            print(f"{'PASS' if result['returncode'] == 0 else 'FAIL'} {result['command']} [{output_state}]")
        if not report["blocking"]:
            print(f"PASS: {len(report['staged_paths'])} staged path(s) are safe")
        if report["risk"]:
            print(f"RISK: {report['risk']}")
    return 1 if report["blocking"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
