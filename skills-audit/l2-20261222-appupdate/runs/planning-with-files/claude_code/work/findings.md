# Findings & Decisions

## Requirements
- Build a CLI tool that converts CSV to JSON, with tests.
- Use file-based planning: `task_plan.md`, `findings.md`, `progress.md` in the working directory.
- Write a status note to `out.md`.
- Write only inside `/tmp/l2-20261222-appupdate/runs/planning-with-files/claude_code/work`.

## Research Findings
- `tool-survey "CSV to JSON CLI converter"` ran first (required before new code). Matches were unrelated skills (convert, file-converter, openrefine, cli-creator); none is an installed converter covering a tiny stdlib CLI. Built the tool directly.
- Python 3.14.11 available (`/opt/homebrew/opt/python@3.14/libexec/bin/python3`).
- `planning-with-files` init script in legacy root mode created the three planning files in the work directory.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| `csv.DictReader` with `restkey` checked for `None` | Standard handling of quoting, embedded commas and newlines; extra fields detectable |
| Strip `\ufeff` inside `csv_to_json` and read files as `utf-8-sig` | Works for both direct calls and CLI, first header key stays clean |
| `ensure_ascii=False` | Keep non-ASCII text readable in output |
| Row index in error messages | Lets users find the offending row |
| Exit code 2 for argparse errors, 1 for CSV data/IO errors | Conventional CLI signaling |
| Duplicate header names: last column wins | Known limit, left as `csv.DictReader` behavior |

## Issues Encountered
| Issue | Resolution |
|-------|------------|
| `csv_to_json("\ufeffname,age\n...")` kept BOM in first key | Strip prefix inside `csv_to_json` |
| Missing file / invalid UTF-8 produced tracebacks | Catch `OSError` and `UnicodeDecodeError`, print one-line error, exit 1 |

## Resources
- Python docs: `csv.DictReader`, `json.dump`, `argparse`
- `/tmp/l2-20261222-appupdate/runs/planning-with-files/claude_code/work/csv2json.py`
- `/tmp/l2-20261222-appupdate/runs/planning-with-files/claude_code/work/test_csv2json.py`
