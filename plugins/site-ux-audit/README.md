# Site UX Audit

Site UX Audit tests a live website, web app, or PWA through a real browser and writes a report of what got in the way, with screenshots and ranked fixes. It reports what it observed. It does not fix, configure, or deploy anything.

## Start a first audit

Add the [public marketplace](https://github.com/RadOrigin-LLC/rad-plugins) once and install Site UX Audit in Codex.

~~~powershell
codex plugin marketplace add RadOrigin-LLC/rad-plugins
codex plugin add site-ux-audit@radesjardins-codex-skills
~~~

For Antigravity, run `agy plugin install .\plugins\site-ux-audit` from a local checkout of the marketplace. Open a new session. In T3 Code, check that the selected provider sees Site UX Audit and can drive a browser.

Try this on a site you have permission to test.

> Use Site UX Audit on my pricing page as a first-time visitor. Can I find what I would pay? Check desktop and a phone-sized viewport. Stop before signup. Show screenshots, rank any obstacles and list what you could not test.

The audit uses your chosen session. Keep the output outside public folders. Review screenshots for personal information before sharing a report. For a comparison after a fix, point the next audit to the earlier report and ask it to retest the same steps.

## What you choose

- **Lens.** First-time visitor (first impression, trust, pricing findability, signup and setup clarity) or beta tester (broken controls, states, edge cases, and what changed since the last report).
- **Depth.** Quick is the default: 8 routes or 40 actions. Focused covers one named journey. Deep Audit follows a coverage plan in resumable batches.
- **Evaluation mode.** Optional. Adds a log of hidden side effects such as requests, cookies, and storage changes.

PWA checks are added automatically when the target has a web app manifest or a service worker.

## Signing in

The skill uses whatever browser and session you point it to: the in-app browser, your own Chrome, or an automation browser. If you are already signed in, it audits that session. It never types passwords, and it does not ask for a separate test account. A separate account is only worth considering when the audit would touch sensitive data.

Because the session is real, the skill stays read-only unless you approve a specific action, and it never signs out or clears cookies, storage, or caches without asking.

It does not need the product's repository or any credentials file. A URL is enough, including a local development server.

## What you get

A report folder, by default `ux-audits/<site-host>/<date>-<lens>-<depth>/`:

| File | Purpose |
| --- | --- |
| `report.html` | The readable report with screenshots |
| `report.md` | The source record, including the coverage ledger |
| `findings.json` | Findings as data, so the next audit can retest each one by ID |
| `screenshots/` | Captures |
| `ledger.md`, `coverage-plan.md`, `checkpoint.md` | Deep or resumable audits |
| `side-effects.md` | Evaluation mode |

## What a successful save means

For an approved change, the audit records confirmation and persistence separately. It leaves the editor, reopens the same record in the same session and checks the saved value. An unavailable read leaves the result unverified. It also compares visible labels with accessible names and reports keyboard behavior separately.

## Checking a report

The report checker finds unfilled placeholders, missing screenshots, dead links, invalid status values, and findings without evidence. Start it through the Python interpreter:

```powershell
python "plugins\site-ux-audit\skills\site-ux-audit\scripts\check_report.py" "path\to\report-folder"
```

The checker validates coverage rows and their links to findings. It accepts the earlier short headings. A clean result means the report passed those checks. An audit can still contain failures or untested work.

When a browser tool supplies independent exact values, add `--observations "path\to\observations.json"` to compare those rows with the [captured evidence](skills/site-ux-audit/references/audit-report-template.md#exact-browser-comparisons). Other observations still need review.

Add `--json` for machine-readable output. It needs only the Python standard library and never changes the report.

Run its tests with:

```powershell
python -m unittest discover -s plugins\site-ux-audit\skills\site-ux-audit\scripts\tests -p "test_*.py"
```

## Requirements and limits

- The host must provide a browser tool that can click, type, and take screenshots. The skill runs a short capability preflight and reports anything the tool cannot do.
- Python is optional and used only by the report checker.
- The accessibility review is basic. It is not a WCAG conformance claim or an assistive-technology test.
- Viewport emulation is not a real phone. PWA install, push notifications, and iPhone or Android differences are listed as manual checks.
- Packaged for Codex, Claude Code, and Gemini CLI. Antigravity also loaded the skill and completed a sample browser retest in T3 Code. Check browser access in each new session.

## Inspiration

This is an original implementation inspired by Chris Noles's public [site-ux-audit concept](https://github.com/cnoles1980/Skills/tree/main/.agents/skills/site-ux-audit). The source repository did not state a license when this implementation was written, so its text was not copied.
