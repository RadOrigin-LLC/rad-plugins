# RAD Repo

RAD Repo helps you pick up work in a Git project after a break or a change of coding agent. It compares the current checkout with your project notes, helps you save a handoff, and shows which checks apply to the files you want to ship.

**Who it's for.** Solo developers and small teams who return to the same project across several coding sessions. It's especially useful if you often spend the first few minutes of a session explaining what changed, which tests ran, or where you stopped.

For example, your last handoff says to finish a search filter on `main`, but today's checkout is on `feature/search` with local edits. Startup flags the mismatch. You can check the edits and the ticket before asking the agent to continue.

For occasional one-off edits, a short README may be enough. If your team needs assignments shared across machines, enforced reviews or required checks, keep using your issue tracker, branch rules and continuous integration.

## Validation and provider switches in 3.5.3

Doctor reads shared instructions once per plan. Ship reads multiple staged files with one Git process and checks the plan, approval and checkout again before starting validation. Each invocation starts fresh. You can keep your current configuration and approval records.

When you switch between Codex and Antigravity in T3 Code, ask Wrapup for one message with the task, limits, last result and next step. It keeps the first useful error in the message even if the old log gets cut short. For unfinished work in one checkout, [the optional read-only check](references/sessions.md#switching-providers) can catch a changed task, different checkout or edited files. Use it only if you can share the whole saved note with the next provider. It never approves commands or authorizes changes.

## Windows checks in 3.5.2

When Git stages `Src/app.py` and your `.rad-repo.json` lists a check for `src`, RAD Repo now includes that check if both names identify the same folder. It keeps `SrcSibling` separate. A newly included command needs your review before it runs. Run Doctor on the staged changes to see the exact list.

Command lists reject empty or whitespace-only entries. Use `[]` for a list with no commands. That list provides no coverage.

## Windows compatibility in 3.5.1

Some Windows editors add a byte order mark to UTF-8 files. RAD Repo now reads handoff headers, `tracks` lists in managed documents and active initiative headers with or without that mark. The checks leave the files unchanged. You can keep your existing handoff.

## Install in Codex

Use Git, Python 3.10 or newer, and a Codex CLI with plugin support. The Python tools use the standard library. Add the marketplace once, then install the plugin.

~~~powershell
codex plugin marketplace add RadOrigin-LLC/rad-plugins
codex plugin add rad-repo@radesjardins-codex-skills
~~~

Open a new session at the repository root. Check that the RAD Repo skills are available. Other clients may load different instructions or expose different tools.

[Download the visual guide](https://raw.githubusercontent.com/RadOrigin-LLC/rad-plugins/main/plugins/rad-repo/guide.html) and save it as `guide.html`, or open the [bundled file](guide.html) in your browser. It includes copyable requests and a print view. The guide itself never accesses your project.

## Start with one request

> Run RAD Repo startup. Show me the branch, local changes, where we left off and what I should verify next. Keep this read-only.

[Startup](skills/startup/SKILL.md) combines Git information with the notes your agent can find. A missing or stale handoff may leave the next task unclear. What you do next depends on the project.

| Your project | What to ask | What to expect |
| --- | --- | --- |
| Empty Git repository | “Set up RAD Repo here. Leave the first commit to me.” | [Repo init](skills/repo-init/SKILL.md) adds a short `AGENTS.md`. Save a handoff when there is work to resume. |
| Existing project | “Find our current ticket and test commands. Show how to use our existing docs before changing anything.” | [Adopt](skills/adopt/SKILL.md) gives a first assessment. You can keep it read-only or approve a small file mapping. |
| Already managed | “Compare my handoff with this branch. Preview any setup changes.” | Check missing files, local edits and the recorded starting commit. A plugin update alone doesn't require editing your project. |

### Keeping your current layout

If the team uses `handbook/now.md` and a directory of decision records, you can add these roles to the root `.rad-repo.json`. Merge them into any existing configuration. Both paths in this example must already exist.

~~~json
{
  "documents": {
    "current_work": {"path": "handbook/now.md", "access": "read"},
    "decisions": {"path": "architecture/adr", "access": "read"}
  }
}
~~~

A read-only current-work source means wrapup should return a draft or save a separate task note. To let RAD write a handoff, choose a dedicated Markdown file and explicitly set its access to `write`. A handbook without RAD's handoff fields needs a manual check before resuming. The other supported roles are `plan` and `lessons`.

Moving from `rad-repo-manager`? Ask for a **legacy migration preview**. The importer can copy the old JSON settings to a new file after review. It leaves the original in place and refuses to overwrite an existing `.rad-repo.json`. Review commands and paths before using them.

## During a session

- **“Recall our decision about authentication.”** [Recall](skills/recall/SKILL.md) searches decision and lesson files by keyword. Check the linked source before relying on a match.
- **“Run RAD Repo doctor for the staged changes.”** [Doctor](skills/doctor/SKILL.md) lists commands, their sources and approval status without running the checks. Its default scope covers all local changes.
- **“Wrap up without committing.”** [Wrapup](skills/wrapup/SKILL.md) records the next action and the checks already run. By default the handoff lives in `docs/handoff.md`. It does not run tests. “Wrapup and commit” requests a local documentation commit.

For parallel work, ask participating agents to [claim tasks and paths](references/sessions.md) in separate linked worktrees. Claims and task notes stay in one clone. They can flag overlap between participating agents. Other editors and separate clones can still change the same files. Choose one person or agent to update the shared handoff. To resume in another client, open the same checkout or share the saved handoff through your usual Git workflow.

## Before publishing code

**“Run RAD Repo ship” authorizes a commit and push.** For a preview, ask for doctor and a review of the staged diff instead. [Ship](skills/ship/SKILL.md) includes wrapup, checks the staged changes and calls for an additional owner decision on high-risk work.

Validation commands come from labeled instructions or `.rad-repo.json`. Inspect each command and the scripts it calls. Approval records a fingerprint of the command set in local Git settings. An unchanged command can run changed code. A passing check only covers what that check tested.

The gate blocks unstaged tracked edits. By default, checks run in the working directory, where untracked or ignored files can affect results. An optional temporary copy of the index works for commands that can run without Git metadata or local dependencies. It provides no security isolation.

A push may trigger your own deployment automation. [Verify release](skills/verify-release/SKILL.md) is a separate read-only request that depends on available deployment evidence. It can return an unverified result.

## Optional reviews

[Repo align](skills/repo-align/SKILL.md) reviews documentation drift. [Complexity audit](skills/complexity-audit/SKILL.md) suggests files to inspect using signals such as size and change frequency. Review the findings before editing. Neither tool establishes code quality or production health.

See the [script reference](scripts/README.md) for command options and the [default documentation layout](references/shelf-spec.md) for projects that use it.

[MIT license](LICENSE)
