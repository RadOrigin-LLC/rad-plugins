#!/usr/bin/env python3
"""Check a finished Site UX Audit report folder.

Run it through the interpreter, never by opening the file:

    python "path/to/check_report.py" "path/to/report-folder" [--json] [--observations FILE]

Exit code 0 means no errors. Warnings do not change the exit code.
Uses only the Python standard library and never changes the report.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

STATUSES = {"PASS", "FAIL", "NOT RUN", "EXCLUDED"}
TYPES = {"Defect", "Clarity", "Gap", "Hypothesis"}
SEVERITIES = {"Blocker", "High", "Medium", "Low"}
CONFIDENCE = {"High", "Medium", "Low"}
EFFORT = {"Small", "Medium", "Large"}
FINDING_STATUS = {"New", "Still there", "Fixed", "Can't check"}
OPEN_STATUS = {"New", "Still there"}

FINDING_ID = re.compile(r"\bUX-\d{3,}\b")
PLACEHOLDER = re.compile(r"\{\{[^{}]*\}\}")
MD_HEADING = re.compile(r"^###\s+(UX-\d{3,})\b", re.M)
MD_LOCAL_PATH = re.compile(r"(?<![\w/.-])(screenshots/[^\s|)\]`\"'<>]+)")
TEMPLATE_LEFTOVERS = (
    "PASS / FAIL / NOT RUN / EXCLUDED",
    "Small / Medium / Large",
    "Fixed / Still there / Can't check",
    "YES / NO / UNKNOWN",
)
TEMPLATE_COMMENT = re.compile(r"<!--\s*(REPEAT|VISITOR ONLY|BETA ONLY|PWA ONLY|EVALUATION ONLY|OPTIONAL)\b")
SECRET_HINTS = (
    (re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{20,}"), "bearer token"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"), "JSON web token"),
    (re.compile(r"(?i)\b(password|passwd|api[_-]?key|secret|access[_-]?token)\s*[=:]\s*[^\s|,;]{6,}"), "credential value"),
)
RECORD_FILES = ("report.md", "ledger.md", "coverage-plan.md", "checkpoint.md", "side-effects.md")


class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []   # (attribute, value)
        self.images = []  # (src, alt or None)
        self.finding_images = {}
        self.article = None

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if attr.get("id"):
            self.ids.add(attr["id"])
        if tag == "a" and attr.get("href") is not None:
            self.links.append(("href", attr["href"]))
        if tag == "article":
            self.article = attr.get("id")
        if tag == "img":
            if self.article:
                self.finding_images.setdefault(self.article, set()).add(attr.get("src") or "")
            self.images.append((attr.get("src") or "", attr.get("alt")))
            self.links.append(("src", attr.get("src") or ""))

    def handle_endtag(self, tag):
        if tag == "article":
            self.article = None


def _is_external(value):
    return bool(urlsplit(value).scheme) or value.startswith("//")


def _inside(folder, relative):
    target = (folder / unquote(relative)).resolve()
    try:
        target.relative_to(folder.resolve())
    except ValueError:
        return None
    return target


def _tables(text):
    """Yield (header cells, row cells, line number) for each Markdown table row."""
    lines = text.splitlines()
    header = None
    fence = None
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            if fence is None:
                fence = stripped[:3]
            elif stripped.startswith(fence):
                fence = None
            header = None
            continue
        if fence or not stripped.startswith("|"):
            header = None
            continue
        content = re.sub(r"(?<!\\)\|$", "", stripped[1:])
        cells = [cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", content)]
        if header is None:
            header = cells
            continue
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        yield header, cells, number


def _finding_sections(text):
    matches = list(MD_HEADING.finditer(text))
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        next_h2 = re.search(r"^##\s", text[match.end():end], re.M)
        if next_h2:
            end = match.end() + next_h2.start()
        yield match.group(1), text[match.end():end]


def _field(section, label):
    match = re.search(r"^- " + re.escape(label) + r"[^:\n]*:[ \t]*(.*)$", section, re.M)
    if not match:
        return None
    value = match.group(1).strip()
    if value:
        return value
    rest = section[match.end():]
    following = re.match(r"\n((?:[ \t]+\S.*\n?)+)", rest)
    return following.group(1).strip() if following else ""


# Earlier reports use the shorter headings. A journey, plan or PWA summary is not a ledger.
COLUMNS = ("ID", "Route or surface", "Control or state", "Expected result", "Actual result",
           "Status", "Friction or finding IDs", "Evidence or limit")
ALIASES = dict(zip(("ID", "Surface", "Action", "Expected", "Actual", "Status", "Finding", "Evidence"), COLUMNS))
EMPTY = {"", "-", "n/a", "none", "tbd", "unknown", "not tested", "not run", "no evidence"}


def _unobserved(value):
    return value.strip(" `*.").lower() in {"", "-", "tbd", "not run", "not tested", "untested", "excluded", "blocked"}


def _coverage(records, errors):
    """Validate statuses throughout. Index actual coverage rows once across both records."""
    rows = {}
    for name, text in records.items():
        seen = set()
        for header, cells, number in _tables(text):
            where = f"{name} line {number}"
            columns = [ALIASES.get(key, key) for key in header]
            ledger = (name in ("report.md", "ledger.md") and "ID" in columns
                      and ("Status" in columns or cells[0].startswith("COV-")))
            if not ledger and "Status" not in columns:
                continue
            if len(cells) != len(columns):
                errors.append(f"{where}: incomplete or shifted row")
                continue
            if ledger and (len(set(columns)) != len(columns) or not set(COLUMNS) <= set(columns)):
                errors.append(f"{where}: use the eight coverage ledger headings")
                continue
            row = dict(zip(columns, cells))
            status = row["Status"]
            if status not in STATUSES:
                errors.append(f'{where}: status "{status}" is not one of PASS, FAIL, NOT RUN, EXCLUDED')
            if not ledger:
                if "Evidence or limit" in row and row["Evidence or limit"].lower() in EMPTY:
                    errors.append(f"{where}: supply evidence or a reason")
                if status in ("PASS", "FAIL"):
                    for field in ("Actual result", "Result"):
                        if field in row and _unobserved(row[field]):
                            errors.append(f"{where}: supply {field}")
                continue
            key = row["ID"]
            if key.lower() in EMPTY or key in seen:
                errors.append(f"{where}: missing or duplicate ledger ID {key}")
                continue
            seen.add(key)
            if key in rows and rows[key] != row:
                errors.append(f"{where}: conflicting copies of {key}")
            rows[key] = row
            for field in ("Route or surface", "Control or state", "Expected result",
                          "Actual result", "Evidence or limit"):
                if status in ("NOT RUN", "EXCLUDED") and field in ("Expected result", "Actual result"):
                    continue
                if (not row[field] or (field == "Evidence or limit" and row[field].lower() in EMPTY)
                        or (field == "Actual result" and _unobserved(row[field]))):
                    errors.append(f"{where} {key}: supply {field}")
    if not rows:
        errors.append("No coverage rows found in report.md or ledger.md")
    return rows


def _check_observations(path, folder, rows, page, data):
    """Check literal comparisons from a separate browser record, never infer meaning from prose."""
    try:
        observations = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return [f"Cannot read browser observations: {exc}"]
    if not isinstance(observations, list) or not observations:
        return ["Expected a nonempty list of browser observations"]
    errors, seen, images = [], set(), {}
    for index, obs in enumerate(observations, 1):
        if not isinstance(obs, dict) or not all(isinstance(obs.get(k), str) and obs[k].strip()
                                               for k in ("id", "surface", "control", "expected", "actual")):
            errors.append(f"Observation {index}: missing ID, surface, control or literal values")
            continue
        key = obs["id"]
        if key not in rows or key in seen:
            errors.append(f"Observation {index}: missing or repeated ledger target {key}")
            continue
        seen.add(key)
        row = rows[key]
        verdict = "PASS" if obs["expected"] == obs["actual"] else "FAIL"
        if [row[k] for k in COLUMNS[1:6]] != [obs["surface"], obs["control"], obs["expected"], obs["actual"], verdict]:
            errors.append(f"{key}: step, surface, values or status conflict with the browser observation")
        if "screenshot" in obs or "sha256" in obs:
            image = obs.get("screenshot")
            target = _inside(folder, image) if isinstance(image, str) and image.startswith("screenshots/") else None
            captures = [p.rstrip(".,;:") for p in MD_LOCAL_PATH.findall(row["Evidence or limit"])]
            if (not target or not target.is_relative_to(folder.resolve() / "screenshots")
                    or not target.is_file() or captures != [image]
                    or hashlib.sha256(target.read_bytes()).hexdigest() != obs.get("sha256")):
                errors.append(f"{key}: screenshot differs from the capture for this step and viewport")
            else:
                images[key] = image
    # When all linked rows have independent captures, the finding must show matching proof.
    for finding in data["findings"]:
        if finding["status"] not in OPEN_STATUS or not set(finding["ledger"]) <= images.keys():
            continue
        fid = finding["id"]
        proof = {images[key] for key in finding["ledger"]}
        listed = {v for v in finding["evidence"] if v.startswith("screenshots/")}
        shown = page.finding_images.get(fid, set())
        if (listed and proof.isdisjoint(listed)) or (shown and proof.isdisjoint(shown)):
            errors.append(f"{fid}: finding images do not match the observed ledger captures")
    return errors


def check(folder, observations=None):
    folder = Path(folder)
    errors, warnings = [], []
    if not folder.is_dir():
        return [f"{folder} is not a folder"], warnings

    md_path, html_path = folder / "report.md", folder / "report.html"
    for required in (md_path, html_path):
        if not required.is_file():
            errors.append(f"{required.name} is missing")
    if errors:
        return errors, warnings

    md = md_path.read_text(encoding="utf-8-sig")
    html = html_path.read_text(encoding="utf-8-sig")
    records = {name: (folder / name).read_text(encoding="utf-8-sig")
               for name in RECORD_FILES if (folder / name).is_file()}

    # Unfilled template text.
    for name, text in (("report.html", html), *records.items()):
        found = sorted(set(PLACEHOLDER.findall(text)))
        if found:
            errors.append(f"{name}: {len(found)} unfilled placeholder(s), for example {found[0]}")
    for name, text in records.items():
        for leftover in TEMPLATE_LEFTOVERS:
            if leftover in text:
                errors.append(f"{name}: template choice list left in place: \"{leftover}\"")
    if TEMPLATE_COMMENT.search(html):
        warnings.append("report.html: template instruction comments (REPEAT, ONLY, OPTIONAL) were left in")

    # HTML links, anchors, and images.
    page = _Page()
    page.feed(html)
    for attribute, value in page.links:
        if not value:
            errors.append(f"report.html: empty {attribute}")
        elif value.startswith("#"):
            if value[1:] and value[1:] not in page.ids:
                errors.append(f"report.html: link to {value} but no element has that id")
        elif _is_external(value):
            continue
        else:
            target = _inside(folder, value.split("#", 1)[0].split("?", 1)[0])
            if target is None:
                errors.append(f"report.html: {attribute} points outside the report folder: {value}")
            elif not target.exists():
                errors.append(f"report.html: {attribute} target not found: {value}")
    for src, alt in page.images:
        if alt is None or not alt.strip():
            errors.append(f"report.html: image has no alt text: {src}")

    rows = _coverage(records, errors)

    # Screenshot paths named in the Markdown records.
    for name, text in records.items():
        for relative in sorted(set(MD_LOCAL_PATH.findall(text))):
            relative = relative.rstrip(".,;:")
            target = _inside(folder, relative)
            if target is None or not target.is_file():
                errors.append(f"{name}: screenshot not found: {relative}")

    # Findings.
    md_findings = {}
    for finding_id, section in _finding_sections(md):
        if finding_id in md_findings:
            errors.append(f"report.md: duplicate finding {finding_id}")
        md_findings[finding_id] = section
    for finding_id, section in md_findings.items():
        for label in ("Evidence", "Reproduction steps", "Recommended change", "How to verify the fix"):
            value = _field(section, label)
            if value is None:
                errors.append(f"report.md {finding_id}: \"{label}\" line is missing")
            elif not value:
                errors.append(f"report.md {finding_id}: \"{label}\" is empty")
        if finding_id not in page.ids:
            errors.append(f"report.html: finding {finding_id} has no element with id=\"{finding_id}\"")
    for html_id in sorted(i for i in page.ids if FINDING_ID.fullmatch(i)):
        if html_id not in md_findings:
            errors.append(f"report.html: finding {html_id} is not under Ranked findings in report.md")

    # findings.json
    data_path = folder / "findings.json"
    if not data_path.is_file():
        errors.append("findings.json is missing")
    else:
        try:
            data = json.loads(data_path.read_text(encoding="utf-8-sig"))
        except ValueError as problem:
            errors.append(f"findings.json is not valid JSON: {problem}")
        else:
            errors.extend(_check_findings_json(data, folder, set(md_findings), rows))
            if observations is not None and not errors:
                errors.extend(_check_observations(observations, folder, rows, page, data))

    # Private values that should have been removed.
    for name, text in (("report.html", html), *records.items()):
        for pattern, label in SECRET_HINTS:
            if pattern.search(text):
                warnings.append(f"{name}: possible {label}; remove private values from the report")
    return errors, warnings


def _check_findings_json(data, folder, md_ids, rows):
    errors = []
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        return ["findings.json: expected an object with a \"findings\" list"]
    for key in ("target", "date", "lens", "depth"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(f"findings.json: \"{key}\" is missing or empty")
    links = {}
    for key, row in rows.items():
        for finding_id in FINDING_ID.findall(row["Friction or finding IDs"]):
            links.setdefault(finding_id, set()).add(key)
    seen, open_ids = set(), set()
    for position, item in enumerate(data["findings"], 1):
        if not isinstance(item, dict):
            errors.append(f"findings.json: finding {position} is not an object")
            continue
        finding_id = item.get("id")
        where = f"findings.json {finding_id or 'finding ' + str(position)}"
        if not isinstance(finding_id, str) or not FINDING_ID.fullmatch(finding_id):
            errors.append(f"{where}: \"id\" must look like UX-001")
        elif finding_id in seen:
            errors.append(f"{where}: duplicate id")
        else:
            seen.add(finding_id)
        for key, allowed in (("type", TYPES), ("severity", SEVERITIES), ("confidence", CONFIDENCE),
                             ("effort", EFFORT), ("status", FINDING_STATUS)):
            if not isinstance(item.get(key), str) or item[key] not in allowed:
                errors.append(f"{where}: \"{key}\" must be one of {', '.join(sorted(allowed))}")
        for key in ("title", "location", "fix"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                errors.append(f"{where}: \"{key}\" is missing or empty")
        for key in ("ledger", "evidence"):
            values = item.get(key)
            if not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values):
                errors.append(f'{where}: "{key}" must be a list of nonempty text values')
                continue
            if key == "evidence":
                for relative in values:
                    if not _is_external(relative):
                        target = _inside(folder, relative)
                        if target is None or not target.is_file():
                            errors.append(f"{where}: evidence file not found: {relative}")
        if isinstance(finding_id, str) and isinstance(item.get("status"), str) and item["status"] in OPEN_STATUS:
            open_ids.add(finding_id)
            refs = item.get("ledger")
            if not refs:
                errors.append(f"{where}: open finding needs a ledger ID")
            elif isinstance(refs, list) and all(isinstance(ref, str) for ref in refs):
                actual = links.get(finding_id, set())
                for ref in sorted(set(refs) - actual):
                    errors.append(f"{where}: missing ledger row or backlink at {ref}")
                for ref in sorted(actual - set(refs)):
                    errors.append(f"{where}: missing reference to ledger row {ref}")
    for finding_id in sorted(set(links) - seen):
        errors.append(f"ledger: {finding_id} missing from findings.json")
    for finding_id in sorted(open_ids - md_ids):
        errors.append(f"findings.json {finding_id}: open finding is not under Ranked findings in report.md")
    for finding_id in sorted(md_ids - open_ids):
        errors.append(f"report.md {finding_id}: not listed as New or Still there in findings.json")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a Site UX Audit report folder.")
    parser.add_argument("folder", help="folder that holds report.md and report.html")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("--observations", help="independent JSON record of exact browser comparisons")
    args = parser.parse_args(argv)
    errors, warnings = check(args.folder, args.observations)
    if args.json:
        print(json.dumps({"ok": not errors, "errors": errors, "warnings": warnings}, indent=2))
    else:
        for line in errors:
            print("ERROR  ", line)
        for line in warnings:
            print("WARNING", line)
        print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
