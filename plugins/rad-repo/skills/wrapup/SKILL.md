---
name: wrapup
description: Save a repository session handoff from Git and recorded validation evidence. Does not run tests or push.
allowed-tools: Read Glob Grep Bash Write Edit AskUserQuestion
---

# Wrapup

Resolve `<plugin-root>` as two directories above this skill directory and `<repo-root>` as the target repository's absolute path. Keep the shell in the target repository. Replace the quoted placeholders below with those absolute paths before running Python.

Leave enough evidence for a new session to continue without guesswork.

## Hard rules

- Use Git and recorded command output as evidence.
- Record validation that already ran. Keep the first useful failure and the scope limit.
  Do not run tests, builds, or linters.
- Read the current handoff before editing it.
- Preserve recovery facts that a new agent would need.
- Carry `## Deferred - do not re-raise` forward. Remove an item only when its wake condition fired or the owner closed it.
- Do not push.

## 1. Gather evidence

Run the read-only snapshot in one batch:

```powershell
python "<plugin-root>/scripts/repo-snapshot.py" "<repo-root>" --json
```

Use the conversation only for validation output that ran during this session. If no proof exists, write `Not recorded this session.`

## 2. Refresh the handoff

Resolve every document through setup.documents. A mapped role overrides the default
path throughout this procedure. Never write a read-only role or replace a missing
mapping. For read-only current work, return the draft in chat or use an assigned
task note. For multiple writers follow ../../references/sessions.md. Only the integrator
updates the shared file. Preserve the starting handoff.hash before drafting.
Use `../../templates/handoff.md` as the shape for a RAD handoff only.

Draft an update to the current handoff instead of replacing useful content with a shorter summary. Keep accurate reconstruction detail. Update stale facts and remove repeated history.

The normal target is 60 lines. If the active work needs more detail, link to the current file under `docs/initiatives/`. When no approved initiative holds the detail, preserve the useful handoff content and report the size note. Do not create a new status or resume document.

Required sections:

- Last completed
- Current focus
- Next action
- Validation
- Watchouts, when needed
- Deferred - do not re-raise

Add the current branch and working-tree state. Use one next action. Write handoff
schema 2 frontmatter and the Resume anchors from snapshot evidence.

## 3. Record durable facts only when evidence exists

When the owner already approved a lasting decision during this session, append one
typed dated line to `docs/decisions.md`. When validated session evidence established
a reusable lesson, append one typed dated line to `docs/lessons.md`. Use the format
in `references/shelf-spec.md`.

When approval or evidence is unclear, put at most one `Memory candidate` in the
closure report. Do not interrupt normal wrapup with a memory question. A full
wrapup may ask once for all real candidates. Design-system decisions belong in
`docs/design.md` and require approval for that exact edit.

## 4. Choose the requested close

### Normal `wrapup`

For all modes save the reviewed handoff through the local publish operation in
../../references/sessions.md with the starting hash. Do not edit the target directly.
On conflict keep both drafts and stop before committing. Normal wrapup leaves changes uncommitted.

### `wrapup and commit`

This phrase authorizes one local documentation commit. Stage only the handoff and the approved decision, lesson, or plan-status files changed by this wrapup. Run `git diff --cached --check`.

If unrelated paths are already staged, stop and show them. Do not mix them into the wrapup commit. When the staged set is clean, commit with `docs: record session handoff`. Do not push.

### `wrapup and ship`

Use the `ship` workflow. Let ship own the commit and push.

## 5. Full reconcile

Run this only when the user asks for a full wrapup or the repository profile is `full`.

- Check whether this session made `AGENTS.md`, `docs/prd.md`, or `docs/plan.md` stale.
- Propose exact edits and ask per user-owned document.
- Make status-only plan edits. A structural plan change creates a planning need.
  Name a RAD Plan skill only when the exact skill is in the current available-skill
  list. Otherwise, report the need without naming RAD Plan. Invoke it only when the
  owner asks or accepts the suggestion.
- Run the read-only `repo-scan.py --no-record` hygiene check. Report findings without fixing them.

## Closure report

```text
Wrapup:
Handoff:      <updated / already current / preserved with size note>
Commit:       <not requested / hash>
Push:         not requested
Working tree: <clean / changed paths remain>
Validation:   <recorded result / not recorded>
Memory:       <appended record ID / one candidate / none>
Next action:  <one action>
```

If the user is switching providers or continuing in T3 Code, include one copyable
message as described under Switching providers in `../../references/sessions.md`.
Keep the task, read-only limit, last result with the first useful error, and proposed
next action in that message. Never rely on chat history to carry an error. Use only
the hash returned by a successful save for an optional checkout check. Offer it
only if the entire saved note is appropriate to share with the next provider.

Stop after this report.
