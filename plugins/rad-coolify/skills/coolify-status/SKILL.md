---
name: coolify-status
description: Report a one-shot, read-only Coolify instance health and deployment overview.
---

# Coolify Status

One-shot status overview of a Coolify instance. Run the checks, present one compact dashboard, flag anything that needs attention. Read-only — this skill never starts, stops, deploys, or modifies anything.

> **Access**: Use the installed CLI first. MCP is optional. Read the package README's `CLI access` section (`../../README.md`, resolved from this skill directory) for connection checks and Windows environment handling. Set `COOLIFY_URL` to the instance base URL and use a team-scoped token with `read`; never print credentials.

> **CLI first**: Read `coolify --help`. For `coolify-cli 0.1.0`, check authenticated access with `coolify --timeout 20 projects list`, then run `coolify status`. Its `coolify resources` and `coolify deployments running` commands provide separate inventories when needed. Use the installed help for a different client; do not copy another CLI's syntax.

## Procedure

The CLI overview already combines health, version, servers, resources and running deployments. Summarize that result without repeating successful calls. If using configured native MCP, discover its available tools and permissions; the adapter names below do not apply to it.

For the bundled MCP adapter, run these read-only checks (steps 1-2 ground everything else; 3-5 can be summarized from fewer calls if the instance is small):

```
Step 1: coolify_healthcheck            → root-level /api/health reachable?
Step 2: coolify_version                → instance version (ground any version-specific advice on THIS, not on docs)
Step 3: coolify_list_servers           → server reachability
Step 4: coolify_list_all_resources     → apps/databases/services with status
Step 5: coolify_list_running_deployments → anything deploying right now?
```

The public health response does not prove authentication. Check authenticated project access before interpreting the overview. Distinguish connection failures from authentication or permission errors; diagnose them before asking for a new token.

## Output format

Present a single compact dashboard:

```markdown
# Coolify Status — <instance URL>

**API**: connected | **Version**: v4.x.x | **Servers**: 2/2 reachable

## Resources
| Name | Type | Status | Notes |
|------|------|--------|-------|
| my-app | application | running:healthy | — |
| my-db | postgresql | running | — |
| umami | service | exited | ⚠ stopped |

## In-flight deployments
None  (or: my-app — in_progress, started 2m ago)

## Needs attention
- umami is stopped — restart with coolify-actions if unintended
```

Rules:
- **Lead with problems.** If anything is stopped, exited, degraded, or unreachable, surface it in the first line of your reply, before the dashboard.
- **All green = one short confirmation** plus the dashboard. Don't pad.
- Statuses like `running:unhealthy` mean the container runs but its healthcheck fails — flag these as problems, not as running.
- Don't speculate on causes here. If something is down, offer the next step: coolify-troubleshoot for diagnosis or coolify-actions to restart.

## Version grounding

Step 2's `coolify_version` result is the source of truth for what this instance supports. Coolify v4 is a rolling beta — features in this plugin's docs may not exist on older instances (shared variable scopes, API token expiration, newer database engines). When advice depends on version, check the instance version first instead of assuming the docs' snapshot.

## Related Skills

- **coolify-actions** — perform the fixes (restart, deploy, env vars)
- **coolify-troubleshoot** — diagnose why something is down
- **coolify-observability** — set up real monitoring so you don't need to ask
