---
name: ship
description: Commit and push reviewed repository work when requested, using the RAD Repo handoff and validation gates. Stops after push.
allowed-tools: Read Glob Grep Bash Write Edit AskUserQuestion
---

# Ship

Resolve `<plugin-root>` as two directories above this skill directory and `<repo-root>` as the target repository's absolute path. Keep the shell in the target repository. Replace the quoted placeholders below with those absolute paths before running Python.

Close the work with reviewed Git state and repository checks. Invoking `ship` authorizes the commit and push. Do not ask again for those two actions, except at the `high` risk stop in step 6.

## Companion-skill rule

RAD Repo Ship owns the exact Git commit and push. RAD Coolify Actions owns platform deployment. RAD Repo Verify Release owns read-only commit-to-production proof.

After a successful push, offer `rad-coolify:coolify-actions` only when the current task needs platform deployment and that exact skill appears in the current available-skill list. Offer `rad-repo:verify-release` only when the current task needs commit-to-production proof and that exact skill appears in the current available-skill list. Ask whether the owner accepts each handoff and wait for acceptance before invoking it. If a skill is absent or the owner declines, report the next step without invoking it. Never invoke a companion silently. Ship still stops after push.

## 1. One context snapshot

Collect Git state, repository signals, freshness, handoff metadata, and phase timing
with one read-only command. Report findings. They block only for a real safety or
contract problem.

```powershell
python "<plugin-root>/scripts/repo-snapshot.py" "<repo-root>" --json
```

## 2. Quick wrapup

Run the normal wrapup steps inline. Preserve useful handoff detail. Ask about a decision or lesson only when session evidence gives a real candidate.

Suggest a RAD Plan skill only when a real planning need exists and the exact skill
appears in the current available-skill list. When it is unavailable, report the need
without naming RAD Plan. Do not invoke it unless the owner asks or accepts the
suggestion.

## 3. Review and stage

```powershell
git status --short
git diff --stat
git add -- <reviewed-paths>
git diff --cached --stat
git diff --cached --check
```

Never use `git add -A`. Stage only requested work and wrapup documents. Stop for unrelated paths, conflict markers, or whitespace errors.

## 4. Run the pre-ship gate

```powershell
python "<plugin-root>/scripts/pre_ship.py" "<repo-root>" --run-validation --json
```

The gate checks staged blobs, high-confidence secret patterns, protected paths, generated output, file size, reviewed contract changes, local command trust, and validation results.

If `AGENTS.md`, `AGENTS.override.md` or `.rad-repo.json` is staged, show its staged diff and ask the owner to approve that contract change. Then rerun with `--allow-contract-change`. This flag does not bypass other findings.

## 5. Resolve trust only when blocked

The pre-ship report includes resolved validation commands, sources, fingerprint,
and timing. Do not run doctor on the normal trusted path. If the gate reports
missing or untrusted validation, run doctor with `--staged` once, show the exact commands and
sources, and gather all needed owner approvals in one round. After explicit
approval, run:

```powershell
python "<plugin-root>/scripts/repo-doctor.py" "<repo-root>" --staged --approve --expect <reviewed-fingerprint> --json
python "<plugin-root>/scripts/pre_ship.py" "<repo-root>" --run-validation --json
```

The approval stays in local Git settings. A changed command requires new approval.

## 6. Review by risk

Use the gate's `risk` value. Review only the staged changes.

- `low` (docs only): skip AI review.
- `normal`: one code review.
- `high`: code review and security review. Then stop before committing. Show the owner the findings, what was fixed, and how to undo the change: `git revert` plus any step it cannot undo, such as a migration, deploy, or data change. Commit only after the owner approves.

Reviewer by client:

- Claude Code: the built-in `/code-review`, plus `/security-review` for `high`.
- Codex: `codex review --uncommitted`. For `high`, run it again with a security-focused prompt.
- Other clients: a fresh subagent with no prior context reviews `git diff --cached`. Without subagents, review it yourself and say so in the report.

If `AGENTS.md` has review rules, apply them when sorting findings.

Keep the loop short:

- Fix each finding or dismiss it with a one-line reason. Leave none unanswered.
- Fix every instance of a flagged bug type, not only the flagged line.
- Re-stage fixes and rerun the step 4 gate.
- After round 1, review only the new changes. Never repeat an answered finding.
- Stop after 3 rounds. Do not commit. Report the open findings and ask the owner whether to rethink the approach.

## 7. Commit and push

Use the successful gate's evidence.base and evidence.tree. Recheck HEAD and
`git write-tree` before commit. Check for new unstaged work, conflicts and untracked
inputs. Stop on drift. Never clean or stash someone else's edits. Checks run in the
working checkout. Disclose untracked inputs and withhold certification if they can
affect the result. When untracked inputs matter, rerun the gate with `--run-validation --isolated`
for checks that support a temporary copy without Git metadata or installed dependencies.
If the environment cannot be reproduced, report unverified. Never install dependencies implicitly.

Create a conventional commit message from the staged diff. Use the user's message hint when supplied.

After commit, compare `git rev-parse "HEAD^{tree}"` and the commit parent to the reviewed
tree and base. For a first commit expect no parent. Stop on mismatch without undoing
the commit. Push only the verified commit to the reviewed current branch. If it is not `main`, state the branch name. Stop on a rejected push. Never force-push, merge, or switch branches without a separate request.

## 8. Report local leftovers

List merged local branches and worktrees. Do not delete them without a separate owner approval.

## Final report

```text
Shipped: <commit> pushed to <remote/branch>
Handoff: <fresh / size note>
Validation: <commands and result>
Review: <risk>, <reviewer>, <fixed> fixed, <dismissed> dismissed, <rounds> round(s)
Timing: <snapshot, validation, and total ship overhead>
Working tree: <clean / remaining paths>
Local leftovers: <count>
```

Stop after this report. Release verification belongs in the separate `verify-release` skill and runs only when the user explicitly asks for it. First-use fit-out belongs in `adopt` or an explicit fit-out request. It never runs inside ship.
