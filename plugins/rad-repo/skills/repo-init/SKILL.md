---
name: repo-init
description: Set up an empty Git repository for RAD Repo. Preserve existing work.
---

# Fresh setup

Run python "<plugin-root>/scripts/repo-snapshot.py" "<repo-root>" --json
using absolute paths. The plugin root is two levels above this skill directory.

Only proceed on setup intent and setup.mode fresh. For no_git explain the missing Git root.
Never initialize Git implicitly. For managed, report what's present and skip writes.
For existing or legacy, follow adopt's preview procedure.

Create only the missing root AGENTS.md from templates/AGENTS.md using exclusive creation.
Do not stamp the model twice. Do not guess product goals, commands, stack, remote or deployment.
If a real task and resume point already exist, use wrapup to save them. Otherwise defer the
handoff until wrapup and create an archive only on first use. No planning interview is required.

Run the snapshot again and report files created, any skipped paths and one useful next action.
Absent checks mean checks are unconfigured. Never approve a placeholder. No commits or pushes.
