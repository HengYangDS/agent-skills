# Task Plan: csv2json CLI

## Goal

A CLI tool that converts a CSV file to a JSON array of row objects, with passing tests.

## Next Step

Implement `csv2json.py` and `test_csv2json.py`, then run the tests.

## Current Phase

Phase 2

## Phases

### Phase 1: Planning files

- [x] Create task_plan.md, findings.md, progress.md in the working directory
- [x] Record requirements and decisions
- **Status:** complete

### Phase 2: Implementation

- [x] Write `csv2json.py` (stdlib csv + json)
- [x] Write `test_csv2json.py`
- **Status:** complete

### Phase 3: Verification

- [x] Run the tests and record results in progress.md
- [x] Write status note to out.md
- **Status:** complete

## Key Questions

1. Where do output values come from? -> CSV cells stay strings; no type guessing.

## Decisions Made

| Decision | Rationale |
|----------|-----------|
| Python stdlib only | No dependency needed for csv/json |
| Values kept as strings | No guessing of numbers/booleans |

## Errors Encountered

| Error | Attempt | Resolution |
|-------|---------|------------|
|       | 1       |            |
