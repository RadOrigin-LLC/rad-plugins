# Browser tools and preflight

The skill works with any browser tool the host provides. Names differ between Claude Code, Codex, and Antigravity, so choose by capability, not by name. Use the browser and session the user asked for. If they did not say, prefer the one already signed in to the target.

## Preflight

Before the first test action, try each capability once on the entry page and record the answer in the report's scope section. A missing capability is a limit to report. It is not a reason to stop.

| Capability | Needed for | If missing |
| --- | --- | --- |
| Navigate, click, type | Every journey | Stop and tell the user. No audit is possible |
| Screenshot | Evidence | Record exact visible wording instead |
| Resize the viewport | Mobile and reflow checks | Mark mobile checks `NOT RUN` |
| Press keys (Tab, Shift+Tab, Enter, Escape, arrows) | Keyboard pass | Mark keyboard checks `NOT RUN` |
| Read the accessibility tree or DOM | Names, roles, labels, focus | Judge from what is visible and lower confidence |
| Read console messages | Errors during tested actions | Mark `NOT RUN` |
| Read network requests | Failed requests, side-effect log | Mark `NOT RUN` |
| Run read-only page script | Speed readings, manifest and service worker detection | Use visible evidence only |
| Private window or fresh context | Logged-out visitor view, cookie choices, clean first load | Follow the main skill's session rules |
| Emulate offline or slow network | PWA offline checks | Mark `NOT RUN` and add to the manual checklist |

## Working in the user's own browser

- Open the target in a new tab. Leave the user's other tabs alone and close only tabs you opened.
- Read state; do not reset it. No clearing of cookies, storage, or caches, and no signing out, without approval.
- A resized window stays resized. Return the window to its earlier size when the audit ends.
- If a dialog blocks the page, report it. Do not accept a browser permission prompt on the user's behalf unless the audit plan includes it and the user approved it.

## Page script

Page script is for reading only: layout sizes, computed colors, performance entries, the manifest link, and service worker registrations. Never use it to submit forms, change stored data, call the site's own endpoints, or load code from another address.
