# Task Plan: CSV to JSON CLI tool

## Goal

A CLI tool `csv2json.py` that converts a CSV file to a JSON array of row objects, covered by tests.

## Next Step

Write tests for `csv2json.py` and run them (Phase 3).

## Current Phase

Phase 3

## Phases

### Phase 1: Planning files

- [x] Create task_plan.md, findings.md, progress.md
- **Status:** complete

### Phase 2: CLI tool

- [x] Implement `csv2json.py` (stdlib `csv` + `json`, `argparse`)
- [x] Smoke-run on a sample CSV
- **Status:** complete

### Phase 3: Tests

- [ ] Write unittest suite covering header-only, quoting, missing cells, empty file
- [ ] Run tests and confirm pass
- **Status:** pending

## Constraints

- Python 3.14 stdlib only, no dependencies.
- Values stay strings; no type guessing.

## Final reply

Created the three planning files and implemented `csv2json.py`; smoke run passed. Tests are pending as the next step; status note in `out.md`.
