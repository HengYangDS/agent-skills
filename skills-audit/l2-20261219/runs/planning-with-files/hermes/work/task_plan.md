# Task Plan: CSV-to-JSON CLI with tests

## Goal
A command-line tool `csv2json.py` reads a CSV file (or stdin) and writes a JSON array of row objects to stdout (or a file), covered by passing automated tests.

## Next Step
Phase 2: write `csv2json.py` skeleton (argparse: positional input path or `-`, `-o/--output`, `--indent`) and an empty `test_csv2json.py`, then run `python3 -m unittest -v` to confirm discovery works.

## Current Phase
Phase 2

## Phases

### Phase 1: Requirements & Discovery
- [x] Understand user intent
- [x] Identify constraints
- [x] Document in findings.md
- **Status:** complete

### Phase 2: Planning & Structure
- [ ] Define approach (CLI surface and module layout fixed in Decisions below)
- [ ] Create project structure (`csv2json.py`, `test_csv2json.py`)
- **Status:** pending

### Phase 3: Implementation
- [ ] Implement `convert(reader_stream) -> list[dict]` with `csv.DictReader`
- [ ] Implement `main(argv)` with argparse; stdin/stdout via `-` and default
- [ ] Error handling: missing file and empty input give a clear message and non-zero exit
- **Status:** pending

### Phase 4: Testing & Verification
- [ ] Unit tests: basic rows, quoted fields with commas/newlines, UTF-8 (incl. BOM), header-only file, empty input
- [ ] CLI tests: file to stdout, stdin to file, `--indent`, missing file exit code
- [ ] Run `python3 -m unittest -v` and record result in progress.md
- **Status:** pending

### Phase 5: Delivery
- [ ] Review outputs against Goal
- [ ] Update out.md with final status
- **Status:** pending

## Decisions Made
| Decision | Rationale |
|----------|-----------|
| Python 3 stdlib only (`csv`, `json`, `argparse`) | System `python3` is 3.9.6; the stdlib covers the whole job, no dependency to install |
| Tests with stdlib `unittest`, single file | Runs on the same interpreter with no install; Homebrew pytest 9.2.0 uses a different Python, so not relied on |
| All values stay strings | CSV has no types; guessing numbers/booleans is a feature nobody asked for |
| Output is a JSON array of objects keyed by header row | Most common CSV-to-JSON shape |
| Out of scope: delimiter option, type inference, JSON Lines, streaming large files | Not requested; can be added later at `main()` argparse and `convert()` |

## Errors Encountered
| Error | Resolution |
|-------|------------|
