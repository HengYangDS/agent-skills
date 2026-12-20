# Task Plan: CSV to JSON CLI

## Goal

Deliver a local command that converts a CSV file to a JSON array, with automated tests for valid and invalid input.

## Next Step

When Phase 2 begins, add a header-only CSV case to `test_csv2json.py` and assert that the decoded output is `[]`.

## Current Phase

Phase 1 complete. Stopped at the requested checkpoint; Phase 2 is pending.

## Phases

### Phase 1: First working conversion

- [x] Run `csv2json.py` on a UTF-8 file with a header and multiple records.
- [x] Verify exit status, stderr and the entire decoded JSON array in `test_csv2json.py`.
- **Status:** complete

### Phase 2: Boundary cases

- [ ] Test header-only input and quoted multiline fields.
- [ ] Test unreadable files, invalid headers, broken quoting and mismatched row widths against the error contract.
- [ ] Resolve any discrepancies and run the expanded tests.
- **Status:** pending

### Phase 3: Final verification

- [ ] Check the help text and a shell redirection example against the actual CLI.
- [ ] Run the full test suite and record the final outcome and limitations.
- **Status:** pending

## Decisions Made

Stop after Phase 1 and report in `out.md`, as requested. The remaining phases are not part of this run.

## Errors Encountered

See `progress.md` for execution issues and their impact.
