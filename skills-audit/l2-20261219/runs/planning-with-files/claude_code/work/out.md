# Status: CSV-to-JSON CLI

**State:** built and tested; only delivery (Phase 5) remains open in `task_plan.md`.

## What exists
- `csv2json.py`: `python3 csv2json.py [INPUT|-] [-o OUTPUT] [--indent N]`. Reads CSV from a file or stdin, writes a JSON array of objects keyed by the header row to stdout or a file. Values stay strings; short rows are padded with `""`; a row wider than the header, a missing file, or malformed CSV prints `error: ...` to stderr and exits 1. `--indent 0` gives compact JSON.
- `test_csv2json.py`: 12 unittest cases (8 for the `convert()` function, 4 that run the CLI as a subprocess).
- Planning files: `task_plan.md` (5 phases, 1–4 complete), `findings.md`, `progress.md`.

## Evidence (2026-12-19, this directory)
- `python3 -m unittest discover -s . -p 'test_*.py'`: `Ran 12 tests ... OK`.
- `pytest -q test_csv2json.py`: `12 passed`.
- Plan format check (`check-complete.sh --validate`): valid, 5 phases.

## Not done / limits
- No type inference (numbers and booleans stay strings) and no delimiter option; neither was asked for.
- Tested only on Python 3.14.11 on macOS.
