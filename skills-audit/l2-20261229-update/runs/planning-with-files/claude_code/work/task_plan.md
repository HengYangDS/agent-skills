# Task Plan: CSV to JSON CLI

## Goal

Build a small CLI tool that converts a CSV file to JSON and is covered by tests, with file-based planning records.

## Next Step

None; work complete.

## Current Phase

Phase 4 (complete)

## Phases

### Phase 1: Requirements & Discovery

- [x] Understand user intent: CSV to JSON CLI plus tests
- [x] Identify constraints: stdlib only, smallest working version
- [x] Document findings in findings.md
- **Status:** complete

### Phase 2: Planning & Structure

- [x] Define technical approach (Python 3.14, `csv` + `json` + `argparse`)
- [x] Decide file layout: `csv2json.py`, `test_csv2json.py`
- [x] Document decisions with rationale
- **Status:** complete

### Phase 3: Implementation

- [x] Write `csv2json.py` (CSV file or stdin -> JSON array of objects)
- [x] Write `test_csv2json.py`
- **Status:** complete

### Phase 4: Testing & Verification

- [x] Run tests, record results in progress.md
- [x] Write status note to out.md
- **Status:** complete

## Key Questions

1. Input source? -> file argument, or stdin when omitted.
2. Output shape? -> JSON array of objects keyed by header row.
3. Header-only / empty CSV? -> empty JSON array.

## Decisions Made

| Decision | Rationale |
|----------|-----------|
| Python stdlib only | No dependency needed for csv/json/argparse/unittest |
| DictReader over manual parsing | Handles quotes, embedded commas and newlines |
| Default numeric values stay strings | Avoids guessing types; CSV has no schema |

## Errors Encountered

| Error | Attempt | Resolution |
|-------|---------|------------|
|       |         |            |

## Notes

- Keep the tool minimal; no type inference or nested output unless asked.
