# Audit Criteria

Use these labels only after observing the affected user action or state.

Keep task completion separate from findings. A task can pass with clarity or consistency issues; a failed accessibility check does not automatically prove the task failed by every input method. Record the affected method and outcome. Distinguish observed friction from an inferred user reaction. Do not claim abandonment, conversion loss, or measured task delay without supporting evidence.

## Finding types

- **Defect:** The action fails, produces the wrong result, or creates an unsafe result.
- **Clarity:** The action works, but its label, feedback, order, or outcome can cause hesitation or a wrong choice.
- **Gap:** The user needs an explanation, state, recovery method, or control that is absent.
- **Hypothesis:** The current path works, but a product change may improve trust, completion, return use, or task speed. State the evidence needed to test it.

## Severity

- **Blocker:** The primary goal cannot be completed, or the result creates serious harm, data loss, or unsafe action.
- **High:** An important path breaks or creates a strong chance of abandonment, mistrust, or a wrong decision.
- **Medium:** The issue causes repeatable delay, rework, or confusion during a meaningful task.
- **Low:** The issue has a limited effect on task completion and is mainly a local clarity or consistency problem.

## Confidence

- **High:** Reproduced with direct browser evidence and no important test limit.
- **Medium:** Observed once or with a tool, environment, data, or access limit.
- **Low:** The evidence is indirect or the expected behavior is uncertain.

## First-time visitor checks

Run these for the visitor lens. Report each as a ledger row.

- First impression: the first screen alone answers what this is, who it is for, and what to do next.
- Label guess: each main control does what its label suggested before the click.
- Findability: pricing, fees, plan limits, contact, about, privacy, and terms can be found from navigation or the footer without site search. Record clicks taken.
- Trust: the business looks real and reachable, with a named company, contact method, and clear terms before payment or signup.
- Plain words: no unexplained jargon, acronyms, or internal product names on the main path.
- Signup and setup: the visitor knows what signup asks for, what it costs, and what happens next. After login, the first screen shows a clear first step.
- Felt speed: note when useful content appeared and any layout jumps or long blank waits. This is an observation, not a performance measurement.

## Basic accessibility thresholds

Use these numbers so results are repeatable. They are leads from a basic review, not a conformance claim.

- Text contrast: at least 4.5 to 1 for body text and 3 to 1 for large text and for the visible edges of controls and focus rings. Measure only when a tool can read the colors; otherwise report low contrast as an observation with a capture.
- Touch and click targets: at least 24 by 24 CSS pixels with spacing, and 44 by 44 for the main actions on mobile.
- Reflow: at 320 CSS pixels wide, content reads without horizontal scrolling, apart from data tables and maps.
- Zoom: at 200 percent, text is not clipped and controls stay reachable.
- Focus: every interactive control shows a visible focus ring, focus order follows reading order, focus is not hidden under sticky bars, and a closed dialog returns focus to its opener.
- Names: every control has an accessible name that matches its visible label. Icon-only controls have a name. Images that carry meaning have alt text.
- Structure: one main heading per page, headings in order, and landmarks for navigation and main content.
- Forms: each field has a programmatic label, errors are stated in text next to the field, and the first error is reachable by keyboard.
- Motion: with reduced motion requested, large animations stop or shorten.

If the host already provides an automated accessibility scanner, run it and treat its output as leads to confirm. Do not load a scanner or any other script from a third-party address into the user's page.

## Speed readings

Felt speed stays an observation. When the tool can run read-only page script, also record largest contentful paint and cumulative layout shift from the browser's performance entries for the first screen. Report them as one lab reading on this machine and network, never as the site's real-user speed.

## Ranking questions

1. Does the issue stop or misdirect the main journey?
2. How many tested routes, states, or user types does it affect?
3. Can another person reproduce it from the recorded steps?
4. Is there a small change that removes the problem?
5. Does the proposed change require product data or user research before work starts?

For each recommendation, give a rough effort estimate with any unknowns and a retest check: starting state, user action, and expected visible outcome. Group the same root issue across screens into one finding with all affected evidence links. Keep distinct user effects separate.
