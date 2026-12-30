# Ryan's Codex Skills

This marketplace contains **5 plugins and 32 skills** for developers who work with coding agents. Each plugin includes instructions and local tools. Install only the ones you need.

| Plugin | Version | Skills | Use it to |
| --- | --- | ---: | --- |
| [RAD Repo](plugins/rad-repo/) | 3.5.3 | 10 | Resume Git work, record handoffs, recall decisions and check staged changes before a push. |
| [RAD Coolify](plugins/rad-coolify/) | 2.1.5 | 10 | Review deployment files and work with a self-hosted Coolify v4 instance. |
| [RAD PARA](plugins/rad-para/) | 1.1.3 | 7 | Review local notes, prepare drafts and organize files with an approved move plan. |
| [RAD Plugin Converter](plugins/rad-plugin-converter/) | 1.2.5 | 4 | Create, audit, convert and prepare Agent Plugins 1.0.0 packages for publication. |
| [Site UX Audit](plugins/site-ux-audit/) | 1.5.0 | 1 | Audit a website or PWA, verify saved changes after reopening and rank issues with screenshots. |

**RAD Repo 3.5.3** reads shared instructions once per validation plan and reads staged files in batches. When switching providers in T3 Code, you can [check a handoff](plugins/rad-repo/references/sessions.md#switching-providers) for changes to the task, checkout or files before resuming work. See the [setup examples](plugins/rad-repo/README.md#start-with-one-request).

## Install in Codex

Use a Codex CLI with plugin support. Add the marketplace once.

~~~powershell
codex plugin marketplace add RadOrigin-LLC/rad-plugins
~~~

The marketplace identifier is `radesjardins-codex-skills`. Run the command for each plugin you want.

~~~powershell
codex plugin add rad-repo@radesjardins-codex-skills
codex plugin add rad-coolify@radesjardins-codex-skills
codex plugin add rad-para@radesjardins-codex-skills
codex plugin add rad-plugin-converter@radesjardins-codex-skills
codex plugin add site-ux-audit@radesjardins-codex-skills
~~~

Open a new session in your project. For a checkout on disk, use `codex plugin marketplace add .` from the marketplace root in place of the GitHub registration command.

## Use a local checkout in Antigravity or T3 Code

Antigravity can install an individual plugin from its directory. For example, run this from the repository root in PowerShell.

~~~powershell
agy plugin install .\plugins\rad-repo
~~~

In T3 Code, check the selected provider's skill list and the working directory. Save a handoff before switching providers and ask the next session to read it. Keep one writer per shared file.

## Try a read-only task first

- “Run RAD Repo startup. Compare my handoff with the current branch and show me the next step. Keep this read-only.”
- “Review this project's Dockerfile and Compose configuration without deploying.”
- “Audit my PARA folder without moving files.”
- “Audit this plugin against Agent Plugins 1.0.0 and list the smallest changes needed.”
- “Use Site UX Audit on my pricing page. Check whether a first-time visitor can find the total cost. Stop before signing up.”

## Requirements and limits

Use Git and Python 3.10 or newer for the repository examples. The local Python tools use the standard library. Some workflows have additional requirements.

- **RAD Repo** can commit and push when you request its ship workflow. Review the commands before approving them. Task claims coordinate linked worktrees within one clone.
- **RAD Coolify** includes four local validators. Live operations require configured access. The skills prefer the installed Coolify CLI. The optional MCP adapter runs through `npx`.
- **RAD PARA** can move files after you review and approve a dry-run ledger. Keep backups of your notes.
- **RAD Plugin Converter** can write manifests and skill files. A passing package check cannot verify runtime behavior in every client.
- **Site UX Audit** needs a browser tool. The optional report checker uses Python. Keep screenshots and reports private, especially for signed-in sessions.

The plugin directories contain both portable manifests and Codex compatibility metadata. Client support varies. The two public indexes are [marketplace.json](marketplace.json) and [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json).

## Optional handoffs

Each plugin works on its own. Use these handoffs when the other skills are available and you approve the next step.

- **Repo to Coolify.** A push can start a configured deployment. Request a separate status check before treating a revision as live. RAD Repo can report when it cannot verify the deployed revision.
- **Plugin Converter to Repo.** Review the package and marketplace first. RAD Repo can then check the staged files and run approved repository checks.

## Source and contributions

The [plugins directory](plugins/) contains the packages. When reporting a problem, include the plugin name and version, what you asked for, what happened and what you expected. Leave out tokens and private project data.

## License

MIT. See [LICENSE](LICENSE).
