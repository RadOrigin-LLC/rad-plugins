"""Coordinate cooperating RAD sessions within one clone. JSON on stdout."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

from repo_context import digest, documents, LEGACY
from repo_contract import load_config, load_contract, repository_profile, validation_plan


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def replace(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(content)
    try:
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def execute(args):
    root = args.root.resolve()
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("select the repository root")
    directory = (root / git(root, "rev-parse", "--git-common-dir")).resolve() / "rad-repo"
    state = directory / "claims.json"
    now = int(time.time())

    def claims():
        return json.loads(state.read_text(encoding="utf8")) if state.exists() else {}

    if args.action == "migrate":
        source, target = root / LEGACY, root / ".rad-repo.json"
        if not source.is_file() or source.is_symlink() or not source.resolve().is_relative_to(root):
            raise ValueError("no local legacy configuration")
        contract = load_contract(root, source)
        repository_profile(contract)
        validation_plan(contract, ["."])
        current = load_config(root)
        diff = {k: {"legacy": contract.config.get(k), "current": current.get(k)}
                for k in sorted(contract.config.keys() | current.keys())
                if k not in current or k not in contract.config or current[k] != contract.config[k]}
        if not args.expect:
            return {"source_hash": digest(source), "target_hash": digest(target),
                    "changes": diff, "status": "compare" if target.exists() else "preview"}
        if target.exists():
            raise ValueError("current configuration exists, compare manually")
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != args.expect:
            raise ValueError("legacy configuration changed")
        with target.open("xb") as output:
            output.write(data)
        return {"created": target.name, "hash": digest(target), "preserved": source.name}
    if args.action == "list":
        return {"scope": "this clone only", "claims": [
            dict(c, expired=c["expires"] <= now) for c in claims().values()]}
    directory.mkdir(exist_ok=True)
    lock = directory / "session.lock"
    with lock.open("x") as stream:
        stream.write(str(os.getpid()))
    try:
        active = claims()
        if args.action == "claim":
            if not args.task or not args.owner or not args.path or args.hours <= 0:
                raise ValueError("claim needs --task, --owner, --path and positive hours")
            paths = []
            for name in args.path:
                path = (root / name).resolve().relative_to(root)
                paths.append(path.as_posix())
            for c in active.values():
                if c["task"] == args.task or any(
                        Path(a).is_relative_to(b) or Path(b).is_relative_to(a)
                        for a in paths for b in c["paths"]):
                    raise ValueError(f"overlap with {c['task']} owned by {c['owner']}, inspect claims")
            key = uuid.uuid4().hex
            active[key] = {"id": key, "task": args.task, "owner": args.owner, "paths": paths,
                           "root": str(root), "branch": git(root, "branch", "--show-current"),
                           "base": git(root, "rev-parse", "--verify", "HEAD"), "expires": now + args.hours*3600}
            replace(state, json.dumps(active).encode())
            return active[key]
        if args.action in ("release", "note"):
            c = active.get(args.id)
            if not c or c["owner"] != args.owner:
                raise ValueError("specify the current claim id and owner")
            if args.action == "release":
                del active[args.id]
                replace(state, json.dumps(active).encode())
                return {"released": args.id}
            if c["root"] != str(root):
                raise ValueError("use the claiming worktree")
        if args.action == "publish":
            role = documents(root)["current_work"]
            target = root / role["path"]
            if role["access"] != "write" or (role["mapped"] and not role["exists"]):
                raise ValueError("handoff is read-only or mapped file missing")
            if not args.expect or digest(target) != args.expect:
                raise ValueError("handoff changed, keep draft and reconcile")
        else:
            target = directory / "notes" / (args.id + "-" + uuid.uuid4().hex + ".md")
        data = sys.stdin.buffer.read()
        if not data.strip():
            raise ValueError("provide UTF-8 Markdown on stdin")
        data.decode("utf8")
        if args.action == "publish" and digest(target) != args.expect:
            raise ValueError("handoff changed, keep draft and reconcile")
        replace(target, data)
        return {"saved": str(target), "hash": digest(target)}
    finally:
        lock.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("action", choices=["list", "claim", "release", "note", "publish", "migrate"])
    for name in ("task", "owner", "id", "expect"):
        parser.add_argument("--" + name)
    parser.add_argument("--path", action="append")
    parser.add_argument("--hours", type=int, default=4)
    try:
        print(json.dumps(execute(parser.parse_args())))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)
