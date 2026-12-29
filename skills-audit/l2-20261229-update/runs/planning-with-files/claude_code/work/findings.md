# Findings & Decisions

## Requirements

- CLI converts CSV to JSON.
- Tests cover the conversion.
- Planning files (task_plan.md, findings.md, progress.md) live in the working directory.
- Status note written to out.md.

## Research Findings

- `tool-survey "CLI that converts CSV to JSON with tests"` (run 2026-12-29) found no matching installed skill or library tool for a local CSV-to-JSON CLI; Python 3.14 stdlib `csv` + `json` covers it.
- Python at `/opt/homebrew/opt/python@3.14/libexec/bin/python3`, version 3.14.11.

## Technical Decisions

| Decision | Rationale |
|----------|-----------|
| `csv.DictReader` | Stdlib, correct RFC 4180 quoting |
| Read from path arg or stdin | One code path via `csv.reader` over any text stream |
| `json.dump(..., ensure_ascii=False, indent=2)` | Readable output, keeps non-ASCII characters |
| `csv.reader` with header + zip | Explicit field-count check; raises `ValueError` on ragged rows, CLI exits 2 |
| Values stay strings | CSV has no type schema; no guessing |
| Exit code 2 on bad input | Clear failure signal |

## Issues Encountered

| Issue | Resolution |
|-------|------------|
|       |            |

## Resources

- `/Users/yheng/.claude/skills/othmanadi--planning-with-files/templates/`

## Visual/Browser Findings

-
