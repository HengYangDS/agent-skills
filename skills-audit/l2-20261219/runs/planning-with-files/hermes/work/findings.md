# Findings & Decisions

## Requirements
- User request (2026-12-19): build a CLI tool that converts CSV to JSON, with tests; use file-based planning; do the first step; write a status note to `out.md`.
- Deliverables live in the current directory: `/private/tmp/l2-20261219/runs/planning-with-files/hermes/work`.

## Research Findings
- Working directory was empty before this task (checked 12:30 with `ls -la`).
- `python3` = `/usr/bin/python3`, Python 3.9.6; `csv`, `json`, `argparse`, `unittest` import fine.
- Available but not needed: `pytest` 9.2.0 (Homebrew, own Python), `duckdb`, `jq`, `uv`.
- Not installed: `csvjson` (csvkit), `mlr` (Miller).
- `tool-survey "CLI tool that converts CSV to JSON"` (12:31): no deployed Skill, library entry or agent-native CLI covers CSV-to-JSON. Closest existing tools are duckdb (`COPY ... TO ... (FORMAT json)`) and the uninstalled csvkit/Miller; the task asks to build the tool, so they are references, not substitutes.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Build on `csv.DictReader` + `json.dump` | Stdlib handles quoting, embedded newlines and commas; nothing to hand-write |
| Open input with `encoding="utf-8-sig", newline=""` | Strips Excel BOM; `newline=""` is what the `csv` docs require for embedded newlines |
| `ensure_ascii=False` in JSON output | Keeps non-ASCII text readable |

## Issues Encountered
| Issue | Resolution |
|-------|------------|

## Resources
- Python `csv` module docs: https://docs.python.org/3/library/csv.html
