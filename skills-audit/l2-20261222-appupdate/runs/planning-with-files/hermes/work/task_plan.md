# Task Plan: CSV to JSON CLI

## Goal

A small CLI, `csv2json.py <input.csv> [output.json]`, that converts a CSV file to a JSON array of objects (one per row, keyed by header) and exits non-zero on bad input, with tests that prove it.

## Next Step

Phase 2: create `csv2json.py` (stdlib `csv` + `json`), then `test_csv2json.py`.

## Current Phase

Phase 1

## Phases

### Phase 1: Requirements & Discovery

- [x] Understand user intent
- [x] Identify constraints and requirements
- [x] Document findings in findings.md
- **Status:** complete

### Phase 2: Planning & Structure

- [ ] Define technical approach
- [ ] Create project structure if needed
- [ ] Document decisions with rationale
- **Status:** pending

### Phase 3: Implementation

- [ ] Write `csv2json.py` (header row -> keys, UTF-8, values as strings)
- [ ] Write `test_csv2json.py` (unittest: happy path, quoting, empty file, ragged row, missing file)
- **Status:** pending

### Phase 4: Testing & Verification

- [ ] Run the test suite and record results in progress.md
- [ ] Fix any failures
- **Status:** pending

### Phase 5: Delivery

- [ ] Write out.md status note
- **Status:** pending

## Key Questions

1. Value typing: keep every CSV value as a string, or coerce numbers? -> Answer: strings; CSV has no types and coercion loses leading zeros. (Phase 1)

## Decisions Made

| Decision | Rationale |
|----------|-----------|
| Python stdlib only (`csv`, `json`, `unittest`) | Zero dependencies; survey found no installed tool that covers a plain CSV->JSON CLI. |
| Values stay strings | Faithful conversion; no silent type guessing. |

## Errors Encountered

| Error | Attempt | Resolution |
|-------|---------|------------|
|       | 1       |            |

## Notes

- Update phase status as work progresses: `pending` to `in_progress` to `complete`.
- Re-read the goal and next step before major decisions.
- Log errors promptly so failed approaches are not repeated.
