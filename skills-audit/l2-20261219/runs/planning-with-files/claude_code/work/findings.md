# Findings & Decisions

## Requirements
- CLI tool that converts CSV to JSON (from the task prompt).
- Tests for it (from the task prompt).
- All files live in this work directory; nothing written elsewhere.
- Planning files, then a status note in `out.md`.

## Research Findings
- `python3` resolves to Homebrew Python 3.14.11 (`/opt/homebrew/opt/python@3.14/libexec/bin/python3`), checked 2026-12-19.
- Stdlib `csv`, `json`, `argparse`, `unittest` import cleanly on it.
- `pytest` is on PATH at `/opt/homebrew/bin/pytest`.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Interface: `csv2json.py [INPUT] [-o OUTPUT] [--indent N]`; INPUT defaults to stdin, OUTPUT to stdout | Smallest useful CLI; pipes work |
| Core is a pure function `convert(text) -> list[dict]` via `csv.DictReader` | Testable without subprocesses; DictReader handles quoting and embedded newlines |
| Values kept as strings | No type inference was asked for; guessing types corrupts IDs like `007` |
| Write JSON with `ensure_ascii=False` | Keeps non-ASCII text readable |

## Issues Encountered
| Issue | Resolution |
|-------|------------|

## Resources
- Python docs: `csv.DictReader`, `json.dump`, `argparse`.
