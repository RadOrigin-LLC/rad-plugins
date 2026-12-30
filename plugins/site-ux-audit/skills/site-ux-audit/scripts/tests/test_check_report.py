"""Run with: python -m unittest discover -s <skill>/scripts/tests -p "test_*.py"."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_report  # noqa: E402

SKILL = Path(__file__).resolve().parents[2]

REPORT_MD = """# Site UX Audit Report

## Core journey

| Step | User goal | Action | Expected | Actual | Status | Friction or finding IDs | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | See plans | Click Pricing | Plans page | Plans page | PASS | UX-001 | screenshots/UX-001-plans.png |

## Coverage ledger

| ID | Route or surface | Control or state | Expected result | Actual result | Status | Friction or finding IDs | Evidence or limit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| COV-001 | /pricing | Plan picker | Price shown | No price shown | FAIL | UX-001 | screenshots/UX-001-plans.png |
| COV-002 | /signup | Submit | Account made | Not tested | EXCLUDED | None observed | Approval gate |

## Ranked findings

### UX-001: Plan picker hides the price

- Type and severity: Gap, High
- Evidence: screenshots/UX-001-plans.png
- Reproduction steps: Open /pricing and choose a plan.
- Recommended change: Show the monthly price on each plan card.
- How to verify the fix: From /pricing, each plan card shows a price.

## Limits and remaining work

- COV-002 signup is behind an approval gate.
"""

REPORT_HTML = """<!doctype html><html lang="en"><head><title>Example UX audit</title></head><body>
<nav><a href="#result">Result</a><a href="#findings">1 finding</a></nav>
<header id="result"><h1>Pricing is hard to read.</h1></header>
<section id="findings"><article id="UX-001"><h3>Plan picker hides the price</h3>
<a href="screenshots/UX-001-plans.png"><img src="screenshots/UX-001-plans.png" alt="Plan cards without prices"></a>
</article></section>
<p><a href="report.md">Full report</a> <a href="findings.json">Findings data</a> <a href="https://example.com">Site</a></p>
</body></html>
"""

FINDINGS = {
    "target": "https://example.com", "date": "2026-01-31", "lens": "First-time visitor", "depth": "Quick",
    "findings": [{
        "id": "UX-001", "title": "Plan picker hides the price", "type": "Gap", "severity": "High",
        "confidence": "High", "status": "New", "location": "/pricing", "fix": "Show the price",
        "effort": "Small", "ledger": ["COV-001"], "evidence": ["screenshots/UX-001-plans.png"],
    }],
}


class CheckReportTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self._tmp.name)
        (self.folder / "screenshots").mkdir()
        (self.folder / "screenshots" / "UX-001-plans.png").write_bytes(b"png")
        self.write("report.md", REPORT_MD)
        self.write("report.html", REPORT_HTML)
        self.write("findings.json", json.dumps(FINDINGS))

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        (self.folder / name).write_text(text, encoding="utf-8")

    def errors(self):
        return check_report.check(self.folder)[0]

    def assertError(self, fragment):
        errors = self.errors()
        self.assertTrue(any(fragment in line for line in errors), errors)

    def test_valid_report_passes(self):
        errors, warnings = check_report.check(self.folder)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(check_report.main([str(self.folder)]), 0)

    def test_missing_files(self):
        (self.folder / "report.html").unlink()
        self.assertError("report.html is missing")

    def test_unfilled_placeholder(self):
        self.write("report.html", REPORT_HTML.replace("Pricing is hard to read.", "{{PLAIN_VERDICT}}"))
        self.assertError("unfilled placeholder")
        self.assertEqual(check_report.main([str(self.folder), "--json"]), 1)

    def test_template_choice_list_left_in(self):
        self.write("report.md", REPORT_MD.replace("| FAIL |", "| PASS / FAIL / NOT RUN / EXCLUDED |"))
        self.assertError("template choice list")

    def test_missing_screenshot(self):
        (self.folder / "screenshots" / "UX-001-plans.png").unlink()
        self.assertError("target not found: screenshots/UX-001-plans.png")
        self.assertError("report.md: screenshot not found")
        self.assertError("evidence file not found")

    def test_wrong_extension_is_caught(self):
        self.write("report.html", REPORT_HTML.replace("plans.png", "plans.jpg"))
        self.assertError("target not found: screenshots/UX-001-plans.jpg")

    def test_dead_file_link_and_anchor(self):
        self.write("report.html", REPORT_HTML.replace(
            '<a href="report.md">', '<a href="#since">Since</a><a href="ledger.md">Ledger</a><a href="report.md">'))
        self.assertError("link to #since")
        self.assertError("target not found: ledger.md")

    def test_link_outside_folder(self):
        self.write("report.html", REPORT_HTML.replace('href="report.md"', 'href="../secret.txt"'))
        self.assertError("outside the report folder")

    def test_image_needs_alt(self):
        self.write("report.html", REPORT_HTML.replace(' alt="Plan cards without prices"', ""))
        self.assertError("no alt text")

    def test_invalid_status(self):
        self.write("report.md", REPORT_MD.replace("| EXCLUDED |", "| SKIPPED |"))
        self.assertError('status "SKIPPED"')

    def test_finding_without_evidence(self):
        self.write("report.md", REPORT_MD.replace("- Evidence: screenshots/UX-001-plans.png", "- Evidence:"))
        self.assertError('"Evidence" is empty')

    def test_finding_missing_from_html(self):
        self.write("report.html", REPORT_HTML.replace('id="UX-001"', 'id="other"'))
        self.assertError('no element with id="UX-001"')

    def test_findings_json_required_and_validated(self):
        (self.folder / "findings.json").unlink()
        self.assertError("findings.json is missing")
        bad = json.loads(json.dumps(FINDINGS))
        bad["findings"][0]["severity"] = "Critical"
        bad["findings"][0]["status"] = "Fixed"
        self.write("findings.json", json.dumps(bad))
        self.assertError('"severity" must be one of')
        self.assertError("not listed as New or Still there")

    def test_fixed_earlier_finding_needs_no_section(self):
        data = json.loads(json.dumps(FINDINGS))
        data["findings"].append({**FINDINGS["findings"][0], "id": "UX-002", "status": "Fixed", "evidence": []})
        self.write("findings.json", json.dumps(data))
        self.assertEqual(self.errors(), [])

    def test_secret_hint_is_a_warning(self):
        self.write("report.md", REPORT_MD + "\nAuthorization: Bearer abcdefghijklmnopqrstuvwxyz012345\n")
        errors, warnings = check_report.check(self.folder)
        self.assertEqual(errors, [])
        self.assertTrue(any("bearer token" in line for line in warnings), warnings)

    def test_shipped_template_is_flagged_until_filled(self):
        template = (SKILL / "assets" / "report-template.html").read_text(encoding="utf-8")
        self.write("report.html", template)
        self.assertError("unfilled placeholder")

    def test_shipped_template_has_no_fixed_image_extension(self):
        template = (SKILL / "assets" / "report-template.html").read_text(encoding="utf-8")
        self.assertNotIn(".jpg", template)
        self.assertNotIn("evidence-index.md", template)

    def test_missing_ledger_is_not_replaced_by_journey(self):
        self.write("report.md", REPORT_MD.split("## Coverage ledger")[0] + "## Ranked findings" +
                   REPORT_MD.split("## Ranked findings")[1])
        self.assertError("No coverage rows")

    def test_coverage_fields_and_row_width(self):
        row = next(line for line in REPORT_MD.splitlines() if line.startswith("| COV-001"))
        fields = row.split("|")
        for status in ("PASS", "FAIL"):
            for index in (2, 3, 4, 5, 8):
                with self.subTest(status=status, field=index):
                    cells = list(fields)
                    cells[6] = status
                    cells[index] = ""
                    self.write("report.md", REPORT_MD.replace(row, "|".join(cells)))
                    self.assertError("supply")
        self.write("report.md", REPORT_MD.replace("| FAIL | UX-001 |", "| SKIP |"))
        self.assertError("shifted")
        self.write("report.md", REPORT_MD.replace("No price shown", r"Price \| missing"))
        self.assertEqual(self.errors(), [])

    def test_unavailable_step_and_other_passes_need_evidence(self):
        for state in ("NOT RUN", "EXCLUDED"):
            self.write("report.md", REPORT_MD.replace("EXCLUDED", state).replace("Approval gate", ""))
            self.assertError("Evidence or limit")
        self.write("report.md", REPORT_MD.replace("PASS | UX-001 | screenshots/UX-001-plans.png", "PASS | UX-001 |"))
        self.assertError("supply evidence")

    def test_unobserved_results_cannot_pass(self):
        for actual in ("Not tested", "NOT RUN", "Untested", "Blocked", "Excluded"):
            self.write("report.md", REPORT_MD.replace("Not tested | EXCLUDED", actual + " | PASS"))
            self.assertError("Actual result")
        self.write("report.md", REPORT_MD.replace("Plans page | PASS", "NOT RUN | PASS"))
        self.assertError("Actual result")

    def test_matching_legacy_tables_conflicts_and_duplicates(self):
        table = REPORT_MD.split("## Coverage ledger")[1].split("## Ranked findings")[0]
        legacy = table.replace("Route or surface", "Surface").replace("Control or state", "Action")
        legacy = legacy.replace("Expected result", "Expected").replace("Actual result", "Actual")
        legacy = legacy.replace("Friction or finding IDs", "Finding").replace("Evidence or limit", "Evidence")
        self.write("ledger.md", legacy)
        self.assertEqual(self.errors(), [])
        self.write("ledger.md", legacy.replace("No price shown", "Price shown"))
        self.assertError("conflicting")
        self.write("ledger.md", legacy.replace("COV-002", "COV-001"))
        self.assertError("duplicate ledger")
        self.write("report.md", REPORT_MD.replace(table, legacy))
        self.write("ledger.md", legacy)
        self.assertEqual(self.errors(), [])

    def test_open_finding_links_are_reciprocal(self):
        for links in ([], ["COV-099"], ["COV-002"], ["COV-001", "COV-002"]):
            data = json.loads(json.dumps(FINDINGS))
            data["findings"][0]["ledger"] = links
            self.write("findings.json", json.dumps(data))
            self.assertError("ledger")
        self.write("findings.json", json.dumps(FINDINGS))
        self.write("report.md", REPORT_MD.replace("None observed", "UX-001"))
        self.assertError("missing reference")
        self.write("report.md", REPORT_MD.replace("None observed", "UX-009"))
        self.assertError("UX-009 missing")
        self.write("report.md", REPORT_MD.replace("FAIL | UX-001", "PASS | UX-001").replace("No price shown", "Price shown"))
        self.assertEqual(self.errors(), [])

    def test_bad_finding_records_are_report_errors(self):
        self.write("findings.json", "null")
        self.assertError("expected an object")
        for field, value in (("ledger", [None]), ("status", {}), ("evidence", 4), ("id", [])):
            data = json.loads(json.dumps(FINDINGS))
            data["findings"][0][field] = value
            self.write("findings.json", json.dumps(data))
            self.assertTrue(self.errors())

    def test_independent_capture_and_literal_values(self):
        receipt = self.folder / "observations.json"
        obs = dict(id="COV-001", surface="/pricing", control="Plan picker", expected="Price shown",
                   actual="No price shown", screenshot="screenshots/UX-001-plans.png",
                   sha256=hashlib.sha256(b"png").hexdigest())

        def check(*items):
            self.write("observations.json", json.dumps(items))
            return check_report.check(self.folder, receipt)[0]

        self.assertEqual(check(obs), [])
        self.assertTrue(check(obs, obs))
        for change in (dict(id="COV-999"), dict(surface="/pricing phone"), dict(control="Other"),
                       dict(sha256="bad"), dict(actual="Price shown"), dict(expected=None)):
            self.assertTrue(check({**obs, **change}), change)
        self.write("report.md", REPORT_MD.replace("FAIL | UX-001", "PASS | UX-001"))
        self.assertTrue(check(obs))
        self.write("report.md", REPORT_MD.replace("No price shown", "Price shown").replace("FAIL | UX-001", "PASS | UX-001"))
        self.assertEqual(check({**obs, "actual": "Price shown"}), [])
        self.write("report.md", REPORT_MD.replace("screenshots/UX-001-plans.png", "screenshots/desktop.png"))
        (self.folder / "screenshots/desktop.png").write_bytes(b"png")
        self.assertTrue(check(obs))
        self.write("report.md", REPORT_MD)
        self.write("report.html", REPORT_HTML.replace("UX-001-plans.png", "desktop.png"))
        self.assertTrue(check(obs))
        self.write("report.html", REPORT_HTML)
        self.write("findings.json", json.dumps(FINDINGS).replace("UX-001-plans.png", "desktop.png"))
        self.assertTrue(check(obs))
        self.write("findings.json", json.dumps(FINDINGS))
        (self.folder / obs["screenshot"]).write_bytes(b"substituted")
        self.assertTrue(check(obs))
        self.assertEqual(check({k: v for k, v in obs.items() if k not in ("screenshot", "sha256")}), [])


if __name__ == "__main__":
    unittest.main()
