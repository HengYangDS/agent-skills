# Task Plan: CSV to JSON CLI

## Goal

Build a command that reads a UTF-8 CSV file and prints a JSON array of objects, with automated tests for valid and invalid input.

## Next Step

When phase 2 starts, add a test that a file containing only `id,name` and a newline produces `[]`.

## Current Phase

Phase 1 complete. Paused at the requested checkpoint before phase 2.

## Phases

### Phase 1: Convert a file and test the command

- [x] Map the header to each row and write one JSON array to standard output.
- [x] Run the command in a test and check the exit code, diagnostics, row order and exact values.
- **Status:** complete

### Phase 2: Check input boundaries

- [ ] Verify header-only files and quoted multiline text.
- [ ] Test invalid headers, inconsistent row widths and missing files for a nonzero exit, a diagnostic and empty standard output.
- **Status:** pending

### Phase 3: Verify delivery

- [ ] Run all tests and reproduce the documented example from the command line.
- [ ] Check that the usage text, actual behavior and recorded results agree.
- **Status:** pending

## Decisions Made

Stop after phase 1 for this request and summarize the evidence and remaining work in `out.md`.

## Errors Encountered

See the [progress log](progress.md) for check results and any limitations.
