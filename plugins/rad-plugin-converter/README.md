# RAD Plugin Converter

RAD Plugin Converter is itself an Agent Plugins 1.0.0 package. It creates, audits, and converts other plugin packages for that standard. Its publish skill guides reviewed marketplace, Git, client, and agent-visible release work. Local conformance checks cannot prove that every client-specific feature will run.

It is for plugin authors who need to move a Claude Code, Codex, mixed, legacy, or standalone Agent Skill package toward the portable format. It does not convert an ordinary application repository into a plugin.

This package checks against Agent Plugins 1.0.0. A passing check applies to that version.

## Skills

| Skill | Use it for | Result |
| --- | --- | --- |
| `create-plugin` | A new standards-based plugin | Portable and Codex manifests plus an optional starter skill |
| `audit-plugin` | A read-only conformance check | Detected formats, errors, warnings, client-only files, and smallest safe fixes |
| `convert-plugin` | A requested migration | An additive portable manifest, safe Agent Skill fixes, and a validation report |
| `publish-plugin` | A reviewed marketplace release | Package, Git, client, and agent-visible publish gates |

## What it checks

- Root Agent Plugins `plugin.json` fields and name rules.
- Immediate `skills/<name>/SKILL.md` discovery and Agent Skills frontmatter.
- Local skill links and package paths that escape the package root.
- Portable `mcp.json` fields, transports, URLs, paths, and embedded credential headers.
- Active OpenAI metadata: an object at `extensions.com.openai` replaces the entire Codex fallback overlay, including when the object is empty.
- Declared skills, MCP config, and onboarding paths in active client manifests: contained package paths must exist. Inline native MCP definitions still need the client's validator.
- Native Claude catalog presence during marketplace checks. A missing catalog is advisory for portable packages and blocks a Claude marketplace release until supplied and validated.
- Client-only files such as `.codex-plugin`, `.claude-plugin`, hooks, agents, commands, LSP, and UI folders.

## How conversion works

For a Codex package, the converter adds root `plugin.json` and keeps `.codex-plugin/plugin.json` for current Codex compatibility.

New packages put OpenAI presentation metadata in root `plugin.json` under `extensions.com.openai` and retain a matching compatibility overlay. Portable skills and MCP discovery still use root `skills/` and `mcp.json`. The inline OpenAI object and fallback overlay do not merge. See the [OpenAI package guide](https://developers.openai.com/plugins/build/plugins).

For a Claude Code package, use a separate target. The source stays unchanged. Hooks have no portable Agent Plugins v1 equivalent. The conversion report records whether each hook remains client-only, becomes an on-demand skill, has a portable replacement, or is an intentional limitation.

The converter can infer `stdio` for a legacy MCP entry with an executable command. It will not guess whether a URL uses Streamable HTTP or SSE. It stops and asks for that choice.

## Local commands

Run these examples from `plugins/rad-plugin-converter` in a marketplace checkout. Adjust the sample paths to match your files. Choose an empty or unused target directory outside the source package.

```powershell
$scriptPath = '.\scripts\rad_plugin_converter.py'
$source = 'C:\work\my-plugin'
$target = 'C:\work\converted-plugin'
$marketplace = '..\..'
python "$scriptPath" audit "$source" --json
python "$scriptPath" create demo-plugin --target 'C:\work\demo-plugin' --description 'Review project notes' --author 'Example' --dry-run --json
python "$scriptPath" convert "$source" --target "$target" --dry-run --json
python "$scriptPath" marketplace "$marketplace" --json
python "$scriptPath" marketplace "$marketplace" --dry-run --json
```

Review the preview before writing. For `create` and `convert`, remove `--dry-run` only after approval. For a Codex package you want to update in place, replace `--target "$target"` with `--in-place` and preview that change first. Keep a separate target for Claude Code sources.

The `marketplace` command audits by default. To write approved changes, replace `--dry-run` with `--apply`. Passing both flags is an error. The tool makes no network calls.

Claude marketplace distribution requires `.claude-plugin/marketplace.json` at the marketplace root. Run `claude plugin validate <marketplace-root>` and then verify actual client discovery before release. A plugin's own Claude manifest is optional for the standard skill layout. See [Claude's marketplace guide](https://code.claude.com/docs/en/plugin-marketplaces) and [manifest reference](https://code.claude.com/docs/en/plugins-reference).

## Limits

- The checks are local package checks. They do not prove every supported client will run each client-specific feature.
- The converter preserves documented client compatibility files. It does not invent a client extension namespace.
- It repairs a skill name only when the directory name is valid and the repair is safe. Missing or misleading descriptions need an author review.
- Publishing, installing, removing old marketplace entries, committing, and pushing follow the exact authorization gates in `publish-plugin`.

## Install

Add the marketplace once, then install the converter.

```powershell
codex plugin marketplace add RadOrigin-LLC/rad-plugins
codex plugin add rad-plugin-converter@radesjardins-codex-skills
```

## License

MIT. See [LICENSE](LICENSE).
