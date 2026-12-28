# Findings & Decisions

## Requirements
- Build a CLI tool that converts CSV to JSON.
- Include tests for the tool.
- Use file-based planning: `task_plan.md`, `findings.md`, `progress.md` in the current directory.
- Do the first step of the plan, then write a status note to `out.md`.

## Research Findings
- The working directory was empty; no existing code, tests or configuration to reuse.
- Python 3 is available on the host and its standard library already provides `csv` (RFC 4180 quoting, embedded commas and newlines), `json`, and `argparse`, which covers the whole tool without dependencies.
- The `planning-with-files` skill initialized the three planning files in legacy root mode; `resolve-plan-dir.sh` found no named plan, so root files are the selected plan.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Python 3, standard library only | No dependency to install or pin; `csv` handles quoting and newlines correctly |
| First row is the header; each later row becomes a JSON object keyed by header | Simple, predictable output; matches common CSV-to-JSON expectations |
| Output is a JSON array of objects on stdout; optional output path argument | Works in pipelines and lets the caller write to a file |
| Tests with `unittest` | Standard library, discovered by `python -m unittest` |
| No type inference in v1 | Keeps values as strings as read; avoids guessing numbers/booleans wrongly |

## Issues Encountered
| Issue | Resolution |
|-------|------------|

## Resources
- Python `csv` module: https://docs.python.org/3/library/csv.html
- Python `json` module: https://docs.python.org/3/library/json.html
- Python `argparse` module: https://docs.python.org/3/library/argparse.html
