# Deep Audit

Use this depth for a thorough UI/UX review. Keep the main skill's authorization, session, evidence, and result rules. Evaluation mode is a separate, optional evidence profile.

## Build the coverage plan

Begin with the supplied target, environment, audience, user goals, and constraints. Inspect the entry page and visible navigation, then map the main page groups and user tasks before detailed testing. State the plan and proceed within the user's request. Ask only when a missing scope decision materially changes the work or an action needs approval.

Save `coverage-plan.md` with this table:

| ID | Page group or task | Routes | Controls and states | Desktop / mobile / keyboard checks | Sample and reason | Status or gate |
| --- | --- | --- | --- | --- | --- | --- |
| PLAN-001 |  |  |  |  |  | NOT RUN |

Include primary and secondary tasks, shared navigation, search and discovery, forms, and relevant account or transaction surfaces. Identify authenticated roles and third-party handoffs without seeking access beyond the user's authorization. Note features that are absent or out of scope instead of inventing tests for them.

Map distinct controls: links, menus, search, filters, sorting, pagination, tabs, accordions, dialogs, tooltips, forms, and sticky or floating controls. Include meaningful content, permission, and state variants. Test representative repeated layouts, record exactly what was sampled, and expand the sample when behavior differs. Never claim every item was tested from a sample.

Update the plan as new surfaces appear. Keep additions tied to the approved goals; list unrelated discoveries as possible follow-up scope.

## Test tasks and states

1. Define each task's expected user-visible outcome before acting. Complete the primary tasks, then secondary tasks and distinct controls. Record actual outcomes and friction separately.
2. Follow valid alternative paths as the site presents them. Check whether users can find the next step, understand choices, and tell whether their task succeeded.
3. Exercise safe validation, empty results, errors, cancellation, backtracking, refresh, deep links, reopening dialogs, and recovery where applicable. Check whether entered values and selected filters survive when expected.
4. Test loading, disabled, success, and permission states when safely reachable. Do not force server errors, submit unapproved actions, or invent data to claim coverage. Record unreachable states and why they remain untested.
5. For a PWA, add the page groups and states in [pwa-checks.md](pwa-checks.md) to the plan. Run each planned task on desktop and mobile and by keyboard where the tools support it. Reuse shared-component evidence only when its behavior and context match; state the reuse. Check menu collapse, dialogs, sticky controls, clipping, scrolling, focus movement and return, keyboard traps, and touch targets.
6. Assess page purpose, information order, visual hierarchy, text readability, spacing, consistency, labels, instructions, feedback, and recovery. Tie each concern to a screen or action and its likely effect. Separate observed problems from design preferences and product hypotheses.

Responsive viewport checks are not proof of real-device behavior. A basic accessibility review is not a full assistive-technology test. Record tool limits, including unavailable network, keyboard, viewport, or accessibility inspection.

## Work in resumable batches

There is no default overall route cap. Use the agreed page groups, tasks, and states as the completion boundary. Honor any user-supplied route, action, time, or spend limit.

By default, checkpoint after each task or 60 test actions, whichever comes first. These are batch boundaries, not a reason to stop the audit or ask for approval again. Continue the next in-scope batch while authorization and tools allow. Never keep discovering and testing unrelated routes indefinitely.

Use the report folder defined in the main skill. Save:

- `report.md`: results, ranked findings, strengths, limits, and links to supporting records.
- `report.html`: the readable view built from `assets/report-template.html`.
- `coverage-plan.md`: inventory, sampling choices, batches completed, and remaining work.
- `ledger.md`: observed checks, actual results, friction, and evidence references.
- `findings.json`: the machine-readable findings list in the report template's format.
- `checkpoint.md`: the "Exact checkpoint" fields in the report template. That list is the only definition of a checkpoint; do not add or drop fields.
- `screenshots/`: task starts, important transitions, findings, and the stopping point. If capture is unavailable, record that limit and retain the visible wording and other available evidence.

Keep the plan, ledger, and checkpoint authoritative; link them from the report instead of maintaining duplicate tables. Update the ledger as work proceeds and save a checkpoint at every batch boundary, failure, approval gate, scope limit, or interruption. Remove secrets and personal values from all saved evidence.

When resuming, read those files first. Verify the current URL, visible state, authentication, viewport, and whether the session is safe to reuse. Re-establish changed state before continuing; distinguish earlier evidence from new observations.

## Finish honestly

Lead with up to three priority findings and a summary of task outcomes. Include the full ranked findings with screenshots or other evidence, reproduction steps, the smallest useful fix, likely effort, and user-visible retest criteria. Report observed strengths as well as problems.

Summarize coverage by planned task and page group, with counts for `PASS`, `FAIL`, `NOT RUN`, and `EXCLUDED`. Show remaining states and sampling limits. Avoid a single numerical UX score that hides task failures or missing coverage.

Call the audit complete against the plan only when every planned check has been tested or explicitly excluded with a reason. If in-scope tasks or states remain `NOT RUN`, call the review partial and identify the next batch. Disclose exclusions even when the audit is complete against its plan. A completed report does not mean every task passed or that the whole site was tested.
