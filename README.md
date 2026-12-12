# Ryan's Codex Skills

A small public marketplace for solo developers and vibe coders who want clearer work from Codex without adding a project-management system.

The plugins add written procedures, templates, and local checks. They can make agent work more consistent, but they do not make Codex infallible or replace review, tests, backups, or product judgment. Installing this marketplace does not add a hosted service, database, account system, or background worker.

The current catalog has 7 plugins and 40 skills. Each plugin targets the published Agent Plugins 1.0.0 release and includes Codex compatibility metadata. Agent Plugins 1.1.0 is a working draft. Agent Plugins standardizes the portable package layout for skills and MCP servers. It does not standardize marketplace installation, permissions, secrets, or client-specific user interfaces. All packages use the MIT License.

## Choose a plugin

| Plugin | Version | Best fit | What it adds |
| --- | ---: | --- | --- |
| [RAD Plugin Converter](plugins/rad-plugin-converter/) | 1.2.4 | Authors creating, auditing, or converting plugin packages | Agent Plugins 1.0.0 checks, bounded conversions, and reviewed marketplace gates; local checks do not prove client runtime support |
| [RAD Brainstorm](plugins/rad-brainstorm/) | 4.1.2 | One person who wants guided idea work before planning | Text-first ideation, source labels, separate evaluation, and a cheap proof step; no shared canvas or guarantee of useful ideas |
| [RAD Plan](plugins/rad-plan/) | 7.1.2 | Solo builders and small teams planning one bounded release | Evidence-backed plans, rescue, replan, and review; it writes planning documents and does not implement code |
| [RAD Repo](plugins/rad-repo/) | 3.5.0 | Solo developers and small teams returning to a Git project across coding sessions | Compare the current branch with saved notes, keep existing docs in place and review checks before pushing |
| [RAD PARA](plugins/rad-para/) | 1.1.3 | People who keep local notes and projects in a PARA system | PARA guidance, read-only audits, summaries, output help, handoffs, and approved ledger-based file moves; no sync service |
| [RAD Coolify](plugins/rad-coolify/) | 2.1.4 | Developers who manage self-hosted Coolify v4 deployments | Deployment guidance, local validators, and optional MCP actions; live actions need client setup, credentials, and user acceptance |
| [RAD Writer](plugins/rad-writer/) | 0.2.1 | People drafting or editing prose with an AI agent | Operation-specific drafting and editing guidance that preserves supplied facts and voice; claim and publication review remain human work |

## What is familiar and what is specific

These plugins use known practices. They do not claim to invent PARA, Five Whys, SCAMPER, implementation plans, handoff notes, or pre-ship checks.

Their value comes from how those practices are joined and limited:

- RAD Plugin Converter creates new dual-format packages and uses a standard migration inventory for existing packages. It keeps portable metadata separate from client files and checks skill and MCP configuration before writing changes. Its local checks catch format errors, not every runtime or client issue.
- RAD Brainstorm uses familiar idea methods. Its specific focus is idea ownership: the user starts, each contribution has a source label, judgment happens later, and the result ends with a test threshold and stop signal.
- RAD Plan resembles other planning assistants and spec templates. It adds bounded repository reading, one maintained plan, outcome coverage, safe recovery fields, rescue and replan paths, plus separate mechanical and judgment checks.
- RAD Repo helps a new session pick up unfinished work. It can flag a handoff from a different branch and save a next action. Task claims cover linked worktrees in one clone. See the [setup examples](plugins/rad-repo/README.md#start-with-one-request).
- RAD PARA applies established second-brain methods. It puts setup, review, distillation, output assembly, and session continuity in one plugin, with approval required before a real folder reorganization.
- RAD Coolify combines familiar deployment guidance with four file-based validators. Its review path runs those checks before it judges health endpoints, service relationships, and deployment intent. Live actions depend on a separate npm MCP package and client-managed credentials.
- RAD Writer uses familiar editing practices. It separates drafting, rewriting, copyediting, proofreading, and review so the agent does not make broader changes than the request permits. It preserves supplied facts and flags missing support, but editing alone does not verify a claim.

## Important limits

Skills are instructions for an AI agent. They can improve consistency, but they cannot guarantee a correct plan, diagnosis, design, file placement, or release.

Agent Plugins 1.0.0 is published, and Agent Plugins 1.1.0 is a working draft. These packages follow the 1.0.0 layout, but portable packaging does not mean that every client supports every skill, MCP server, or Codex-specific feature.

The bundled scanners use rules and heuristics. Their findings are evidence to review. They are not proof of code quality, document meaning, or personal productivity.

Some workflows can edit files. RAD Repo can commit and push when the user invokes its ship workflow. RAD PARA can move files after a full move plan receives approval. Each plugin README states its write boundary.

The local Python scripts have no required third-party packages. The JSON validators can use the optional jsonschema package when it is already installed.

## Add the marketplace

Use a Codex CLI build that provides the plugin commands:

~~~powershell
codex plugin marketplace add RadOrigin-LLC/rad-plugins
~~~

The marketplace name is radesjardins-codex-skills.

## Install plugins

Install only the plugins you want:

~~~powershell
codex plugin add rad-plugin-converter@radesjardins-codex-skills
codex plugin add rad-brainstorm@radesjardins-codex-skills
codex plugin add rad-plan@radesjardins-codex-skills
codex plugin add rad-repo@radesjardins-codex-skills
codex plugin add rad-para@radesjardins-codex-skills
codex plugin add rad-coolify@radesjardins-codex-skills
codex plugin add rad-writer@radesjardins-codex-skills
~~~

The plugins do not require each other. Companion handoffs are conditional, require the exact loaded skill, and need user acceptance.

## Companion workflows

| Workflow | Ownership |
| --- | --- |
| Brainstorm -> Plan -> Repo | Brainstorm owns idea evidence. Plan owns the implementation plan. Repo owns repository execution. |
| PARA Express -> Writer | PARA Express owns source-note gathering and the outline. Writer owns the accepted writing operation. |
| Repo Ship -> Coolify Actions -> Repo Verify Release | Ship can commit and push reviewed work. Deployment is separate. Verify Release checks available evidence and may report that the revision is unverified. |
| Plugin Converter Publish -> Repo Ship | Plugin Converter owns package and client release gates. Repo Ship can supply an approved repository Git contract. |

## Example requests

- "Audit this Codex plugin for Agent Plugins 1.0.0, then convert it in place."
- "Create a new Agent Plugins 1.0.0 package with one starter skill."
- "Run a quick brainstorm and let me give my ideas first."
- "Create a full implementation plan from this repository."
- "Run RAD Repo startup. Compare the handoff with this branch and show local changes. Keep it read-only."
- "Audit this PARA folder without changing anything."
- "Review this project for Coolify deployment risks."
- "Proofread this report without changing its meaning or voice."

The plugin pages list every skill, its output, and its limits.

## Source and contributions

Everything that installs is visible under [plugins](plugins/). Issues and pull requests should include the plugin name, the request that triggered the problem, what happened, and what the user expected.

## License

MIT. See [LICENSE](LICENSE).
