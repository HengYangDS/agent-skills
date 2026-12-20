# Task Plan: CSV-to-JSON CLI with tests

## Goal
A command-line tool `csv2json.py` that reads CSV (file or stdin) and writes a JSON array of objects keyed by the header row, with a passing unittest suite.

## Next Step
Phase 5: report the result to the user (files, test run, out.md); then mark "Deliver to user" done and Phase 5 complete.

## Current Phase
Phase 5

## Phases

### Phase 1: Requirements & Discovery
- [x] Understand user intent
- [x] Identify constraints
- [x] Document in findings.md
- **Status:** complete

### Phase 2: Planning & Structure
- [x] Define approach
- [x] Create project structure
- **Status:** complete

### Phase 3: Implementation
- [x] Execute the plan
- [x] Write to files before executing
- **Status:** complete

### Phase 4: Testing & Verification
- [x] Verify requirements met
- [x] Document test results
- **Status:** complete

### Phase 5: Delivery
- [x] Review outputs
- [ ] Deliver to user
- **Status:** in_progress

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Python 3 stdlib only (`csv`, `json`, `argparse`) | All present on Python 3.14.11; no dependency needed for this job |
| Tests with stdlib `unittest` | Runs anywhere Python runs; pytest is installed and can also collect them |
| Output: JSON array of objects keyed by header | The common meaning of "CSV to JSON"; values stay strings (no type guessing) |
| Short rows pad missing fields with ""; rows wider than the header are an error (exit 1) | Silent data loss on wide rows is worse than a clear refusal |
| `--indent 0` means compact one-line JSON | `json.dumps(indent=0)` would still insert newlines, which nobody wants from "0" |
| Output always ends with one newline | Text-file convention; the one test failure was my expectation omitting it |

## Errors Encountered
| Error | Resolution |
|-------|------------|
| First test run: `test_file_to_file_with_indent` expected no trailing newline | Test expectation was wrong; added `\n` to it |
