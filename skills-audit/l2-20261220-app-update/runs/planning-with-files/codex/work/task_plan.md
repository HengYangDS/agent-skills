# Task Plan: CSV to JSON CLI

## Goal

Build a command that converts a CSV file to a JSON array and verify it with automated tests. This session covers phase 1 and a status note in `out.md`.

## Next Step

When phase 2 begins, add a test that expects `[]` for a file containing only the header `id,name`.

## Current Phase

Phase 1 complete. Paused before phase 2 at the requested checkpoint.

## Phases

### Phase 1: Deliver a working conversion with smoke tests

- [x] Run `python3 csv_to_json.py INPUT.csv` and check the JSON array for quoted commas, leading zeros, empty fields and row order.
- [x] Check that a short row after a valid row produces an error on stderr, exit code 2 and empty stdout.
- [x] Run the focused tests and record the result and next action in `out.md`.
- **Status:** complete

### Phase 2: Verify boundary cases

- [ ] Check header-only input against `[]` and a quoted multiline field against its original text.
- [ ] Check that duplicate headers, malformed quoting and an unreadable path each yield a diagnostic and no JSON.
- [ ] Run `python3 -B -m unittest discover -v` and compare the collected cases with both phases before reporting completion.
- **Status:** pending

## Decisions Made

See `findings.md` for the input and output contract and choice of tools.

## Errors Encountered

See `progress.md` for check results and recovery notes.
