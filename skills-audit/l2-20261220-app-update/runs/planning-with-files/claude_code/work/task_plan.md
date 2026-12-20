# Task Plan: CSV-to-JSON CLI with tests

## Goal

A small Python CLI that converts a CSV file (or stdin) to a JSON array of objects, with passing tests, in `/tmp/l2-20261220b/runs/planning-with-files/claude_code/work`.

## Next Step

None — task complete; results in `out.md`.

## Current Phase

Phase 4 (complete)

## Phases

### Phase 1: Requirements & Discovery

- [x] Understand user intent
- [x] Identify constraints and requirements
- [x] Document findings in findings.md
- **Status:** complete

### Phase 2: Planning & Structure

- [x] Define technical approach
- [x] Create project structure if needed
- [x] Document decisions with rationale
- **Status:** complete

### Phase 3: Implementation

- [x] Write tests first
- [x] Implement csv2json.py
- [x] Run tests until green
- **Status:** complete

### Phase 4: Testing & Verification

- [x] Verify all requirements met
- [x] Document test results in progress.md
- [x] Write status note to out.md
- **Status:** complete

## Key Questions

1. Input source? Positional path or stdin.
2. Number parsing? Keep values as strings (no type guessing) — lossless and predictable.

## Decisions Made

| Decision | Rationale |
|----------|-----------|
| Python stdlib (`csv`, `json`, `argparse`, `unittest`) | No dependencies to install; Python 3.14 present |
| Values stay strings | Type guessing corrupts leading zeros and dates |
| Single module `csv2json.py` + `test_csv2json.py` | Smallest complete change |
| `restkey="null"` on DictReader | In-memory result matches emitted JSON key for extra fields |

## Errors Encountered

| Error | Attempt | Resolution |
|-------|---------|------------|
| `ModuleNotFoundError: csv2json` before implementation | 1 | Expected red step; implemented module |
| Extra-field test failed: key was `None`, JSON emits `"null"` | 1 | Set `restkey="null"` so both match |

## Notes

- Status note goes to `out.md` in the work directory.
