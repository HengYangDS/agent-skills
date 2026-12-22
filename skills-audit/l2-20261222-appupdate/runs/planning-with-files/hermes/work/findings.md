# Findings & Decisions

## Requirements

- CLI tool that converts CSV to JSON.
- Tests covering the converter.
- Planning files in the project root; status note in `out.md`.

## Research Findings

- `tool-survey "CSV to JSON CLI converter"` (run 2026-12-22 in the work dir): no installed tool or skill covers a plain CSV->JSON CLI. Library hits (`convert`, `file-converter`) are unrelated generic converters. Nothing to adopt.
- Host Python is 3.9.6, so stdlib only: `csv`, `json`, `unittest`, `argparse`.

## Technical Decisions

| Decision | Rationale |
|----------|-----------|
| `csv.DictReader` for parsing | Handles quoting, embedded newlines, BOM via `utf-8-sig`. |
| Reject rows with too few/too many fields | `DictReader` silently fills `None` / puts extras under `None` key; check field count per row and exit 2. |
| Output to stdout by default, file if a second arg is given | Simplest CLI that pipes and writes. |

## Issues Encountered

| Issue | Resolution |
|-------|------------|
| write_file resolved relative paths to the skill templates dir (shell cwd persisted there) | Use absolute paths under the work dir. |

## Resources

- Python docs: `csv.DictReader`, `argparse`.

## Visual/Browser Findings

- none
