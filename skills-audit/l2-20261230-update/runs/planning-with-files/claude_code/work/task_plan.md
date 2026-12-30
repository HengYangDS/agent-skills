# Task Plan: CSV to JSON CLI

## Goal
Deliver a tested command-line tool, `csv2json.py`, that reads a CSV file and prints the rows as a JSON array of objects to stdout, with a passing unittest suite.

## Next Step
Phase 2: define the CLI contract (input argument, header mapping, empty and ragged rows, exit codes) in findings.md and fix the file layout (`csv2json.py`, `test_csv2json.py`).

## Current Phase
Phase 2 (pending; Phase 1 complete)

## Phases

### Phase 1: Requirements & Discovery
- [x] Understand user intent: a CSV-to-JSON CLI tool with tests, planned through file-based planning
  - Check: request restated in findings.md Requirements
- [x] Identify constraints: runtime available, existing tools surveyed
  - Check: `python3 --version`, `import csv, json`, and `tool-survey "CSV to JSON conversion CLI"` run and recorded
- [x] Document in findings.md
  - Check: findings.md has Requirements, Research Findings, Technical Decisions filled
- **Status:** complete

### Phase 2: Planning & Structure
- [ ] Define the CLI contract: `python3 csv2json.py <file.csv>` prints a JSON array of row objects (header row = keys); non-zero exit with a message on missing file or unreadable CSV
  - Check: contract written in findings.md under Technical Decisions
- [ ] Create project structure: `csv2json.py` and `test_csv2json.py` in the work directory, no other files
  - Check: `ls` shows both files
- **Status:** pending

### Phase 3: Implementation
- [ ] Implement the converter with Python 3.14 stdlib only (`csv`, `json`, `sys`)
  - Check: `python3 csv2json.py sample.csv` prints a valid JSON array of objects
- [ ] Handle quoted fields, embedded commas/newlines, empty fields, UTF-8, and ragged rows (short rows padded with empty strings, extra cells kept under the header count or rejected — decide in Phase 2)
  - Check: each case has a test in Phase 4
- **Status:** pending

### Phase 4: Testing & Verification
- [ ] Write unittest cases in `test_csv2json.py`: basic rows, quoted fields, embedded newline, empty field, UTF-8, ragged row, missing file exit code
  - Check: `python3 -m unittest test_csv2json -v` passes with every case listed
- [ ] Verify each test would catch its bug (e.g. break the converter on one case and see it fail)
  - Check: observed failure output recorded in progress.md
- **Status:** pending

### Phase 5: Delivery
- [ ] Review outputs: task_plan.md, findings.md, progress.md, out.md, code and tests
  - Check: `sh "$PWF_SKILL_DIR/scripts/check-complete.sh" --validate <task_plan.md>` passes
- [ ] Write the status note to out.md
  - Check: out.md exists and matches actual state
- **Status:** pending

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Python 3.14 stdlib only | `csv` and `json` handle quoting and escaping correctly; no dependency; repo declares Python 3.14 |

## Errors Encountered
| Error | Resolution |
|-------|------------|
|       |            |
