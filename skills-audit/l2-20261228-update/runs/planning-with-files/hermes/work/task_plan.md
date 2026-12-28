# Task Plan: CSV to JSON CLI

## Goal
Deliver `csv2json.py`, a stdlib-only CLI that converts a headed CSV file into a JSON array of row objects, with automated tests.

## Next Step
Phase 2: implement `csv2json.py` and its unittest file in the current directory, then run the tests.

## Current Phase
Phase 2

## Phases

### Phase 1: Requirements & Discovery
- [x] Understand user intent
- [x] Identify constraints
- [x] Document in findings.md
- **Status:** complete

### Phase 2: Implementation
- [ ] Write `csv2json.py` (CSV read, JSON write, INPUT and optional OUTPUT args)
- [ ] Write `test_csv2json.py` covering header mapping, quoted fields, unicode, and error exit
- **Status:** pending

### Phase 3: Verification
- [ ] Run the unittest suite and confirm all tests pass
- [ ] Run the CLI manually on a sample CSV
- **Status:** pending

### Phase 4: Delivery
- [ ] Review outputs and write the status note
- **Status:** pending

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Python 3 stdlib only (`csv`, `json`, `sys`, `unittest`) | No dependencies needed; stdlib covers CSV and JSON fully |
| CLI is `python3 csv2json.py INPUT.csv [OUTPUT.json]` | Optional output path; stdout when omitted |
| Each CSV row maps header names to string values | Minimal faithful conversion; no type guessing |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| `PWF_SKILL_DIR` used in the same command as its assignment expanded empty | Called `init-session.sh` by its absolute path |
