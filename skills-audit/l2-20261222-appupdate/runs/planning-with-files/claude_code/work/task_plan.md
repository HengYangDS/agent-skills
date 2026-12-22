# Task Plan: CSV to JSON CLI

## Goal
A small stdlib-only Python CLI (`csv2json.py`) that converts a CSV file or stdin into a JSON array of objects keyed by header, with a unittest suite covering the edge cases.

## Next Step
None; all phases complete and validated.

## Current Phase
Done

## Phases

### Phase 1: Requirements & Discovery
- [x] Understand user intent (CSV -> JSON CLI plus tests, file-based planning)
- [x] Identify constraints (work only in the task directory; stdlib only; smallest complete tool)
- [x] Document in findings.md
- **Status:** complete

### Phase 2: Planning & Structure
- [x] Define approach: `csv.DictReader` + `json.dump`, one module, one test file
- [x] Create project structure (legacy root planning files, code and tests beside them)
- **Status:** complete

### Phase 3: Implementation
- [x] Write `test_csv2json.py` first and see it fail (3 failures, 8 errors: `csv2json.py` missing)
- [x] Implement `csv2json.py`
- **Status:** complete

### Phase 4: Testing & Verification
- [x] Run full test suite green (14 tests OK)
- [x] Spot-check CLI on stdin, file input, `-o`, `--indent`, bad rows, missing file, invalid UTF-8
- [x] Document test results in progress.md
- **Status:** complete

### Phase 5: Delivery
- [x] Write `out.md` status note
- [x] Validate plan and review all output files (check-complete: 5/5 phases, format valid)
- **Status:** complete

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Python 3.14 stdlib (`csv`, `json`, `argparse`, `unittest`) | No dependency needed; csv module handles quoting, embedded commas/newlines |
| Input from path, `-`, or omitted (stdin); output to stdout or `-o` | Smallest useful CLI surface |
| Extra fields in a row raise an error; short rows fill missing fields with `""` | Avoid silent data loss or `null` surprises |
| Duplicate header names: last column wins (DictReader behavior) | Not guarded; noted as a known limit |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| BOM kept on first header key when calling `csv_to_json` directly | Strip `\ufeff` inside `csv_to_json` |
| Missing file and invalid UTF-8 printed tracebacks | Catch `OSError`/`UnicodeDecodeError`, print `csv2json: ...`, exit 1; added 2 tests |
