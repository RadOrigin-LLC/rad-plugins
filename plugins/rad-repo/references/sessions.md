# Working with other agents

Use a separate worktree per writer if the team already allows it. A claim coordinates
participating agents in linked worktrees of one clone. Separate clones need a shared
tracker. No local claim can prevent another tool editing a file.

Run Python from the target checkout. Supply real absolute paths and a unique owner.
Use claim after explicit task assignment on a committed branch. List before claiming.

```powershell
python "<plugin-root>/scripts/repo-session.py" "<repo-root>" list
python "<plugin-root>/scripts/repo-session.py" "<repo-root>" claim --task T42 --owner alex --path services/api --hours 4
python "<plugin-root>/scripts/repo-session.py" "<repo-root>" note --id <claim-id> --owner alex
python "<plugin-root>/scripts/repo-session.py" "<repo-root>" release --id <claim-id> --owner alex
```

Repeat --path for additional scopes. Supply the note as UTF-8 Markdown on stdin.
Save paths, checks, blockers and next action. Notes stay under the common Git directory
in rad-repo/notes. Preserve the returned path. Export deliberately for another clone.
On expiry inspect the worktree and notes and confirm ownership before releasing and
reclaiming. Expiry never deletes work. A busy lock means retry after the writer finishes.
If a writer crashed, verify its PID and pending drafts before owner-approved lock recovery.

One integrator saves the shared handoff. Pass the complete reviewed UTF-8 Markdown on
stdin to `python "<plugin-root>/scripts/repo-session.py" "<repo-root>" publish --expect <starting-hash>`.
Use handoff.hash from the starting snapshot, including missing for first creation.
Publish writes the local handoff only. If the hash changed, retain the draft, reconcile
both accounts and preview again. Never bypass the check by copying in a newer hash.
The lock coordinates RAD writers. External editors do not participate.
