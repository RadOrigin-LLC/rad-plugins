# Site UX Audit Report

Use this structure for `report.md` at the chosen depth, then build `report.html` from `assets/report-template.html` with the same content. Quick reports may keep a small ledger inline. For Deep Audit or resumable evidence, link the saved ledger, plan, and checkpoint rather than duplicating them. Include the evidence index when evidence is saved to files. Include hidden side effects only for evaluation mode. Keep the chat response to the result, up to three priorities, key limits, and links to the full report.

## Result

- Plain verdict in one or two short sentences:
- Coverage result: complete against the plan / partial, with reason
- Task completion results and separate usability friction:
- Up to three priority findings:
- Best first fix:
- Observed strengths and supporting evidence:

## Quick wins

| Finding | Severity | Effort | Smallest fix |
| --- | --- | --- | --- |
| UX-001 |  | Small / Medium / Large |  |

Sort by severity, then smallest effort.

## First impression (visitor lens)

- What is this?
- Who is it for?
- What do I do next?
- Entry point tested:
- Felt speed:
- First-screen capture:

## Since last report (beta tester lens, when an earlier report exists)

| Earlier finding | Now | Evidence |
| --- | --- | --- |
| UX-001 | Fixed / Still there / Can't check / New |  |

## Scope

- Target and environment:
- Browser session used: signed-in session supplied by the user / private window / fresh automation context:
- Lens, audit depth, and evidence profile:
- Signup or login handoff: not offered / declined / done by user (list steps):
- Route, action, time, or spend limits; batch size when applicable:
- Date and time:
- Browser and authentication state:
- Desktop viewport:
- Mobile viewport:
- Primary user goal:
- Routes visited:
- Tools or checks unavailable:

## Coverage summary

For Deep Audit, link `coverage-plan.md`. Include the tested controls and states, sample sizes and reasons, and remaining work for each planned group. Counts describe checks, not a UX score.

| Task or page group | PASS | FAIL | NOT RUN | EXCLUDED | Sampling and remaining states |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

## Core journey

Repeat for each tested task. State whether the final outcome was observed; a gated final step leaves task completion incomplete. "Expected" is the guess from the control's label, written before the action. Mark steps the user handled as user-reported.

| Step | User goal | Action | Expected | Actual | Status | Friction or finding IDs | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 |  |  |  |  | PASS / FAIL / NOT RUN / EXCLUDED | None observed / UX-001 |  |

## Evidence index

| Evidence ID | Type | Route or state | Captured UTC | Path or excerpt | Related ledger or finding IDs |
| --- | --- | --- | --- | --- | --- |
| EVID-001 | Screenshot / wording / console / request |  |  |  |  |

## Coverage ledger

| ID | Route or surface | Control or state | Expected result | Actual result | Status | Friction or finding IDs | Evidence or limit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| COV-001 |  |  |  |  | PASS / FAIL / NOT RUN / EXCLUDED | None observed / UX-001 |  |

Keep one row per check. Use separate rows for confirmation and reopening. Give skipped rows a reason in the last column. Cite only the relevant capture or visible wording. Escape a literal table separator as `\|`. A finding can explain friction on a passing step. For each New or Still there finding, link all and only the coverage rows that name it. Earlier Fixed or Can't check entries can keep historical references.

### Exact browser comparisons

If an independent browser run supplies literal comparisons, pass that JSON file with `--observations`. Never reconstruct it from the report. Use only safe values. For example, a recorded read after returning to a saved profile might contain the following.

```json
[
  {"id":"COV-004","surface":"/profile 390px","control":"Reopen display name","expected":"Sky","actual":"Sea"}
]
```

Match the surface (including viewport), control and values in the row exactly. Matching values require PASS. Different values require FAIL. When the run captured an image, include `screenshot` with its relative `screenshots/...` path and `sha256` with its original lowercase SHA-256. Cite that one capture for this row. Text evidence is sufficient without a capture. The checker compares only the supplied observations. Review the remaining evidence by hand. Keep these instructions and private raw records out of the published report.

## Ranked findings

For each finding, report:

### UX-001: Finding title

- Type and severity:
- Location:
- User goal:
- Action:
- Expected result:
- Actual result:
- User effect:
- Evidence:
- Reproduction steps:
- Recommended change:
- Likely effort and uncertainty:
- How to verify the fix: starting state, action, and expected user-visible result
- Confidence and limits:

## Product hypotheses

For each hypothesis, state the observed signal, proposed change, expected result, likely effort, and evidence needed before implementation. A simple static design sketch may illustrate a fix; label it as an idea, not a shipped change.

## Installed app (PWA) checks

Include when the target is a PWA. Each row is also a ledger row. Add the manual phone checklist for anything the browser tool could not prove.

| Check | Result | Status | Evidence or limit |
| --- | --- | --- | --- |
| Manifest and install |  |  |  |
| Standalone navigation |  |  |  |
| Offline and poor connection |  |  |  |
| Updates and stale content |  |  |  |
| Session and sign-out |  |  |  |
| Permission prompts |  |  |  |
| Phone behavior |  |  |  |

Manual checks for a real phone:

- [ ]

## Hidden side effects

| ID | Action | Network or browser-state change | Expected | Actual | Evidence | Status or limit |
| --- | --- | --- | --- | --- | --- | --- |
| SIDE-001 |  |  |  |  |  | PASS / FAIL / NOT RUN / EXCLUDED |

## Exact checkpoint

- Target, environment, audit depth, and evidence profile:
- Current plan or batch ID and remaining tasks and states:
- Last completed ledger ID:
- Route and action counts; remaining user-supplied budget:
- Current URL and visible state:
- Last completed action:
- Next ledger ID, route, and safe action:
- Authentication, viewport, and browser state:
- Open gates, blockers, and unavailable tools:
- Evidence folder and last screenshot:
- Browser state changes and reset steps:
- Session safe to reuse: YES / NO / UNKNOWN

## Limits and remaining work

List all `NOT RUN` and `EXCLUDED` items. Include approval gates, login walls, third-party surfaces, coverage-limit cutoffs, missing tools, and any state that could not be reached safely. For a partial Deep Audit, identify the next batch and safe starting action.

## findings.json

Save this file beside `report.md` in every audit. It lists every finding in this report, plus every earlier finding that was retested. Paths are relative to the report folder.

```json
{
  "target": "https://example.com",
  "date": "2026-01-31",
  "lens": "First-time visitor",
  "depth": "Quick",
  "findings": [
    {
      "id": "UX-001",
      "title": "Short finding title",
      "type": "Defect",
      "severity": "High",
      "confidence": "High",
      "status": "New",
      "location": "/pricing, plan picker",
      "fix": "Smallest useful change in one sentence",
      "effort": "Small",
      "ledger": ["COV-004"],
      "evidence": ["screenshots/UX-001-plan-picker.png"]
    }
  ]
}
```

Allowed values: `type` is Defect, Clarity, Gap, or Hypothesis. `severity` is Blocker, High, Medium, or Low. `confidence` is High, Medium, or Low. `effort` is Small, Medium, or Large. `status` is New, Still there, Fixed, or Can't check. Findings marked New or Still there must also appear under Ranked findings. `evidence` may be empty only when the finding explains why no capture is attached.
