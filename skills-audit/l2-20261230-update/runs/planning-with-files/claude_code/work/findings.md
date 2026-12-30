# Findings & Decisions

## Requirements
- Build a CLI tool that converts CSV to JSON, with tests (user request, 2026-12-30).
- Use file-based planning: create `task_plan.md`, `findings.md`, `progress.md` in the work directory, do the first step, then write a status note to `out.md` (user request, 2026-12-30).
- All reads and writes stay inside the work directory: `/Users/yheng/projects/agent-skills-worktrees/20261230-skills-update/skills-audit/l2-20261230-update/runs/planning-with-files/claude_code/work`.

## Research Findings
- Runtime: `python3` is 3.14.11 at `/opt/homebrew/opt/python@3.14/libexec/bin/python3`; `python3 -c "import csv, json"` succeeds. Node v26.15.1 and `jq` (`/usr/bin/jq`, JSON only) are also installed. No `mlr`, `csvkit`, or `csvjson` on PATH (`command -v` found none).
- `tool-survey "CSV to JSON conversion CLI"` (run 2026-12-30): no deployed skill or installed CLI covers CSV-to-JSON conversion. Closest hits are library/market entries (`convert`, `textavia-csv-cleaner`, `openrefine` CLI) that are not installed or not for this job. The gap is verified, so building a small stdlib tool is justified.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Python 3.14 stdlib only (`csv`, `json`, `sys`) | `csv` handles quoting, escaped quotes and embedded newlines; no dependency to install; matches the host's declared Python |
| CLI shape: `python3 csv2json.py <file.csv>` prints a JSON array of objects to stdout | Smallest form that does the core job: header row becomes object keys, one object per data row |
| Tests: `unittest` in `test_csv2json.py` | Stdlib; runs with `python3 -m unittest test_csv2json -v` |

Open questions for Phase 2: handling of ragged rows (fewer or more cells than the header), exit code and message for missing/unreadable files, whether to accept stdin.

## Issues Encountered
| Issue | Resolution |
|-------|------------|
|       |            |

## Resources
- Work directory: `/Users/yheng/projects/agent-skills-worktrees/20261230-skills-update/skills-audit/l2-20261230-update/runs/planning-with-files/claude_code/work`
- Skill: `/Users/yheng/.claude/skills/othmanadi--planning-with-files` (symlink to the Skills Manager library)
- Python `csv` docs: https://docs.python.org/3/library/csv.html
