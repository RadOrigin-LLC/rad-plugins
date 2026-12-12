---
name: adopt
description: Use an existing repository in place, preview a RAD Repo upgrade, or migrate legacy rad-repo-manager configuration without moving project files.
---

# Use existing work in place

Resolve plugin root two directories above this skill directory. Use absolute paths.
Start with `python "<plugin-root>/scripts/repo-snapshot.py" "<repo-root>" --json`.
For a fresh Git repo follow repo-init. Never change source, commit or push during adoption.

## First brief, no writes

Inventory tracked and untracked names before reading bodies. Check README links,
current-work notes, task tracker, decisions, applicable client instructions, manifests,
CI and recent activity for the requested package. Skip generated, vendor, archive and
private material. A folder with code but little history is still an existing project.
Read at most 20 relevant files or 10,000 lines initially. State what was skipped.
Offer a broader inventory only on request, in batches of 50 documents or 10,000 lines.

Name the likely current task and the evidence, the package checks and where they run,
conflicts and one safe next action. Distinguish documented, approved, passed and failed.
When two sources disagree ask only which governs the task. Preserve names and terminology.
A tracker can remain authoritative. Use a local link when available.

## Optional setup

Show a single preview of the exact paths, diffs and rollback steps. Use the smallest
change. Keep effective instructions and existing files in place. No mandatory AGENTS.md,
new handoff, copied decisions or archive. Default custom roles to read. For example:

```json
{"documents":{"current_work":{"path":"handbook/now.md","access":"read"},"decisions":{"path":"architecture/adr","access":"read"}}}
```

Merge only approved roles into .rad-repo.json. Supported roles are current_work, plan,
decisions and lessons. Paths are repo-relative Markdown. Read-only decisions or lessons
can point to existing directories. Agree on a specific writable handoff before using write.
Never overwrite a handbook just because it describes current work. Do not replace a missing
mapping with a second authority. Show every change before writing and confirm the original
snapshot hashes still match. On drift stop and regenerate the preview. No change means no write.

Review each candidate command, source, working directory and side effects. RAD checks run
from the root, so represent package checks with explicit paths. Ask before execution.
Run only approved local build/test checks. Record failures without repairs. Never run
deploys or migrations. Use doctor for separate persistent trust. Never infer it from a pass.

## Updates and legacy imports

- For an existing model compare local managed text to a known prior template and the new
  template. Preserve all owner text. Unknown base, local changes or a future schema mean
  preview only. Do not rewrite a project to record a new plugin version. Use repo-align
  only for requested deeper cleanup.
- If .rad-repo-manager.json exists, run
  `python "<plugin-root>/scripts/repo-session.py" "<repo-root>" migrate`.
  Review every changed field, scope, shipping rule and command. With both files present
  compare and stop. Never replace the current file. For a supported legacy file alone,
  apply only after approval by repeating migrate with `--expect <source_hash>`.
  It copies settings only and retains the old file. Never import command approvals.
- Run snapshot and doctor again. Verify the same task and original files. Show any
  unmapped roles or unverified commands. Repeat the preview and expect zero pending
  approved edits. For rollback show the inverse diff only if applied hashes still match.
  Never remove files or restore changed owner content automatically.
