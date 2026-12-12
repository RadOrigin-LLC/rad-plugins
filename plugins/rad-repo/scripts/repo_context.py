"""Shared document roles and read-only setup decisions."""
import hashlib
from pathlib import Path

from repo_contract import load_config

DEFAULTS = {"current_work": "docs/handoff.md", "decisions": "docs/decisions.md",
            "lessons": "docs/lessons.md", "plan": "docs/plan.md"}
LEGACY = ".rad-repo-manager.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "missing"


def documents(root: Path):
    config = load_config(root).get("documents", {})
    if not isinstance(config, dict) or set(config) - set(DEFAULTS):
        raise ValueError("unknown document role or invalid documents object")
    result = {}
    for role, default in DEFAULTS.items():
        entry = config.get(role, {"path": default, "access": "write"})
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError(f"invalid document mapping: {role}")
        name = Path(entry["path"])
        path = root / name
        access = entry.get("access", "read")
        if (not name.parts or name.is_absolute() or name.drive or ".." in name.parts
                or ".git" in (s.lower() for s in name.parts)
                or not path.resolve().is_relative_to(root.resolve())
                or access not in ("read", "write")
                or not (name.suffix.lower() == ".md" or
                        (role in ("decisions", "lessons") and path.is_dir() and access == "read"))):
            raise ValueError(f"invalid path or access for {role}")
        result[role] = {"path": name.as_posix(), "access": access, "mapped": role in config,
                        "exists": path.exists()}
    return result


def setup(root, git, roles):
    old, new = root / LEGACY, root / ".rad-repo.json"
    agents = root / "AGENTS.md"
    stamped = agents.is_file() and "rad-repo-doc-model:" in agents.read_text(encoding="utf8", errors="replace")
    migration = None
    if old.is_file():
        previous = load_config(root, old)
        current = load_config(root)
        migration = {"status": "compare" if new.exists() else "preview",
                     "source_hash": digest(old), "target_hash": digest(new),
                     "different_fields": sorted(k for k in previous.keys() | current.keys()
                                                if previous.get(k) != current.get(k))}
    if not git["available"]:
        mode = "no_git"
    elif migration and not new.exists():
        mode = "legacy"
    elif stamped or new.exists():
        mode = "managed"
    elif not git["head"] and not any(p.name != ".git" for p in root.iterdir()):
        mode = "fresh"
    else:
        mode = "existing"
    return {"mode": mode, "migration": migration, "documents": roles,
            "missing_mappings": [k for k, v in roles.items() if v["mapped"] and not v["exists"]],
            "client_files": [p for p in ("GEMINI.md", "CLAUDE.md", ".github/copilot-instructions.md",
                                         ".gemini/settings.json") if (root / p).is_file()],
            "instructions_hash": digest(agents), "config_hash": digest(new)}
