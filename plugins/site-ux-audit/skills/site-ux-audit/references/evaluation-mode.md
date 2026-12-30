# Evaluation mode

Apply these requirements in addition to the main audit skill.

### Evaluation profile

Use this profile when the user asks for evaluation mode or detailed side-effect evidence. It can accompany Quick, Focused, or Deep Audit and does not change the chosen depth. Durable or resumable evidence alone does not require this profile; use the Deep Audit file layout for a resumable audit at any depth, keeping that depth's coverage limits.

Evaluation mode adds these rules:

- Require a target, environment, named tasks, and coverage limits before browser work. Deep Audit uses its coverage plan and batch limits rather than a fixed route cap. Ask for any missing value that cannot be inferred safely.
- Observe the rendered product before reading source code. Read source only after the browser phase when the user asks for diagnosis, or when source is required to start the approved local target.
- Do not fix, configure, deploy, seed, or change product data. Treat remediation as a separate request.
- Use the report folder defined in the main skill. Use a repository report path only when the user asks or repository instructions declare one.
- Save the Deep Audit file set from [deep-audit.md](deep-audit.md) plus `side-effects.md`. At Quick or Focused depth, `coverage-plan.md` is optional. Treat `ledger.md`, `side-effects.md`, and `checkpoint.md` as authoritative; summarize and link their final state from `report.md`. Record unavailable tool evidence instead of inventing it.
- Evaluation mode tightens the checkpoint rhythm: update `checkpoint.md` at least every five ledger rows, in addition to the Deep Audit batch boundaries, and immediately after a failure, approval gate, interruption, or scope limit.


For evaluation mode, capture screenshots at the main-journey start, each important state transition, every failure or unclear state, and the stopping point. A routine page visit does not require a screenshot. Record exact visible wording for calls to action, instructions, validation, errors, empty states, success states, and any text that changes the user's decision.


### Check hidden side effects in evaluation mode

When tools permit, record before-and-after changes caused by tested actions:

- Successful and failed `POST`, `PUT`, `PATCH`, and `DELETE` requests.
- Cookies, local storage, session storage, and service-worker registrations.
- Redirects, new tabs, downloads, and browser permission prompts.
- Console errors, failed background requests, analytics calls that expose unexpected data, and form-value preservation after back, refresh, or recovery.

Do not trigger a mutating request to inspect it. If an approved action may send email, start a job, change server data, or contact a third party, record that possible effect and the available evidence. Never claim server-side absence from browser evidence alone. Remove tokens, cookies, personal values, and sensitive request data.

Follow the main skill's session and unexpected-mutation rules. Observe storage and cookie changes without clearing or resetting anything in the user's session; a check that needs a clean starting state runs in a private window or fresh context, or is marked `NOT RUN`. Record incidental browser-state changes only through tools that allow it, with private values removed. Update the checkpoint immediately if an unexpected product mutation occurs.

### Leave an exact evaluation checkpoint

Write `checkpoint.md` with the "Exact checkpoint" fields in [audit-report-template.md](audit-report-template.md). Fill every field; write "none" instead of leaving one blank.

Do not include tokens, cookies, private form values, or personal data in evidence.
