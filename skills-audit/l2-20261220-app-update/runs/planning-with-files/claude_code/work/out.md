# Status note

Task: build a CSV-to-JSON CLI tool with tests, using file-based planning.

## Status: complete

## What was built

- `csv2json.py` — stdlib-only CLI. Usage: `python3 csv2json.py [input.csv] [-o out.json] [--indent N]`.
  Reads a CSV file or stdin, writes a JSON array of objects keyed by the header row.
  - Values stay strings (leading zeros preserved); `ensure_ascii=False` keeps non-ASCII text readable.
  - Missing trailing fields become `""`; extra fields beyond the header land under the `"null"` key.
  - Empty input or header-only input produces `[]`.
  - Missing input file exits 1 with an `error:` message on stderr.
- `test_csv2json.py` — 10 unittest cases (7 unit, 3 CLI via subprocess). All pass:
  `python3 -m unittest test_csv2json -v` → `Ran 10 tests ... OK`.

## Planning files

- `task_plan.md` — goal, phases (all complete), decisions, errors.
- `findings.md` — requirements, technical decisions, issues.
- `progress.md` — phase log, test results table, error log.

## Known limit

Ragged rows with more fields than headers are kept under `"null"` rather than rejected (marked as a `shortcut:` comment in `csv2json.py`).
