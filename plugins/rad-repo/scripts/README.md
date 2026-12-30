# rad-repo scripts

These scripts use the Python standard library. Run the Bash examples from this
`scripts` directory with Python 3.10 or newer and Git. Set `project` to the
repository you want to inspect. Substitute your own file paths in the examples.

```bash
project="/path/to/repository"
```

## Executable contract

### `repo_contract.py`

Discovers root and scoped `AGENTS.md` files and nonempty `AGENTS.override.md` overrides, excludes dependency, build, worktree,
template, and fixture trees plus out-of-repository symlinks, parses labeled validation commands, records each command
source, and merges optional global or path-scoped commands from `.rad-repo.json`.
Every configured scope must name an existing file or directory inside the repository.
Use `.` for the root. Relative paths, normalized paths such as `docs/../Src` and
absolute paths inside the repository work. A scope names the Git path of a link.
It does not expand to every file under the link target. On Windows, case variants
match only when they identify the same file or directory. Doctor retains your
original scope spelling in the approval record.

Each configured command must contain non-whitespace text. An empty list adds
no checks and covers no files. The JSON report lists paths without
matching commands. When `allow_empty` is false, doctor flags missing coverage
and `pre_ship.py --run-validation` blocks shipping for uncovered staged paths.

```bash
python repo_contract.py "$project" src/app.py --json
```

### `repo-doctor.py`

Shows profile, path scopes, validation command sources, command fingerprint, local
approval state, document-model version, and packaged resource state. `--approve`
adds the reviewed fingerprint to local Git settings. Doctor never runs validation.
The default review includes unstaged and untracked files. Use `--staged` with
staged changes and no explicit paths to review the shipping scope.

```bash
python repo-doctor.py "$project" --json
python repo-doctor.py "$project" --staged --json
```

### `pre_ship.py`

Checks staged content for protected paths, selected generated directories and file
size. Secret patterns apply to blobs up to 1 MiB. Review the diff yourself.
With `--run-validation`, missing checks block unless `validation.allow_empty` is true.
Commands require approval and must pass. A scan without this flag runs no checks
from the project.

It also reports `risk`: `low` for docs-only changes, `high` when a path matches a built-in
sensitive pattern (CI workflows, auth, billing, migrations, installers, deploy files) or
`shipping.high_risk_paths`, and `normal` otherwise. Ship uses it to pick review depth.

```bash
python pre_ship.py "$project" --json
```

Add `--run-validation` to execute approved commands. Exit `1` means shipping
is blocked. Review staged contract changes before adding `--allow-contract-change`.
This flag cannot bypass unstaged contract edits.

Validation results include per-command and total timing so slow repository checks
can be scoped or moved to CI with evidence.

### `repo-snapshot.py`

Collects Git state, repository scan output, document freshness, workflow profile,
handoff metadata, and phase timing in one read-only JSON result for startup and ship.

```bash
python repo-snapshot.py "$project" --json
```

### `memory-recall.py`

Searches decisions and lessons by keyword and optional repository path. It returns
up to five matches by default. Mapped prose can produce unverified candidate lines. It never writes.

```bash
python memory-recall.py "$project" "validation scope" --path src/api --json
```

## Context validators

### `code-hotspots.py`

Ranks tracked source files by recent Git changes and file size. It excludes common
generated and dependency folders, reports raw evidence, and detects available
quality tools without running or installing them.

```bash
python code-hotspots.py "$project" --months 12 --limit 10 --json
```

### `repo-scan.py`

Reports deterministic shelf drift, size budgets, instruction files, and malformed
active initiatives. A completed scan exits `0` even when it finds issues.
Inspect the JSON severity and findings. A missing project path returns `2`.

### `doc-freshness.py`

Reports commit-distance trust bands. Managed docs may add frontmatter `tracks:` paths.
The report then identifies missing paths and code changes since the document's last
commit. This is stronger evidence than age alone but is not proof that prose is
semantically current.

### `vocab-lint.py`

Uses `.rad-repo.json` vocabulary profiles. `advisory` is the default and exits
`0`; `strict` emits error findings and exits `1`; `off` disables synonym checks.

### `doc-contradiction.py`

Checks PRD non-goals against plan commitments and locked decision constraints against
plan objectives. Matching is lexical/containment-based and must be reviewed before
editing authoritative docs.

### `doc-redundancy.py`

Checks managed shelf docs and active initiatives for substantial cross-document
duplication while filtering common template headings. Medium findings exit `1`.

### `audit-user-content.py`

Audits user-owned portions of all in-repository `AGENTS.md` files for dead paths and
orphan terminology. It never edits content and exits `0` with advisory findings.

## Configuration

Use [the template](../templates/repo.json) as a starting point for an optional
`.rad-repo.json`. Preserve existing settings. The default profile is `core`.
Each tool checks the settings it uses. Review the complete configuration manually.

## Tests

```bash
python tests/run_all.py
```

The runner skips the standalone mirror test when the mirror is absent.
Fixtures cover malformed Markdown, nested instructions and monorepos, Unicode and Windows-style paths,
out-of-root symlinks, Git and no-history repositories, staged blobs, and configured
exceptions.

## Local sessions and migration

See [coordination](../references/sessions.md) for claim, list, note, release and conditional
publish. See [adoption](../skills/adopt/SKILL.md) for migrate and role mapping.
Use `--expect` with `--approve` to check the fingerprint before approving. Use
`--revoke` with the exact fingerprint to withdraw approval.
Snapshot schema 1 groups paths under git.changes. The handoff resume verdict is separate
from freshness. Run a detailed Git diff on demand. The gate reports base and tree hashes,
includes removals and both sides of moves, and rejects mixed tracked checkouts.

Use --run-validation --isolated for root-relative checks that work in a temporary
index checkout. It excludes untracked files and has no Git metadata or preinstalled
project dependencies. It is not a security sandbox. Mixed tracked edits still block.
