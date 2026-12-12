---
name: doctor
description: Diagnose RAD Repo validation declarations, command trust, path scopes, or missing resources without running project validation.
---

# RAD Repo Doctor

Resolve `<plugin-root>` as two directories above this skill directory and `<repo-root>` as the target repository's absolute path. Keep the shell in the target repository. Replace the quoted placeholders below with those absolute paths before running Python.

Explain the repository contract before another workflow runs it.

## Check

Run this from the target repository using the absolute paths resolved above.

```powershell
python "<plugin-root>/scripts/repo-doctor.py" "<repo-root>" --json
```

Use `python3` when `python` is unavailable.

Report:

- Active `core` or `full` profile.
- All local changes grouped by status and nearest instruction files. Use --staged for shipping.
- Each validation command and its source.
- `validation.allow_empty` state.
- Local command approval state.
- Document-model stamp state.
- Missing packaged resources.

If no commands were found, name each affected path and show where RAD Repo looked. Recommend a labeled command in the nearest `AGENTS.md` or an exact `.rad-repo.json` entry. Do not invent a command.

## Approve commands

When `approval_required` is true, show the exact command list and ask once. After explicit approval, run:

```powershell
python "<plugin-root>/scripts/repo-doctor.py" "<repo-root>" --approve --expect <reviewed-fingerprint> --json
```

Approval writes the command fingerprint to local Git settings. It is clone-local and never enters a commit. A command change invalidates the old approval.

## Boundaries

- Do not run validation, builds, tests, deploys, or migrations.
- Do not approve commands without the owner's explicit answer.
- Do not edit repository files during diagnosis.
- Treat a missing document-model stamp as an upgrade note. It does not prove the repository is unsafe.

Keep scope identical for approval. List approvals from JSON. Revoke only an explicitly selected fingerprint with `--revoke <fingerprint>`.
