# Findings & Decisions

## Requirements

- CLI tool converts CSV to JSON.
- Tests cover the conversion.
- File-based planning: task_plan.md, findings.md, progress.md in cwd.
- Status note written to out.md.

## Research Findings

- Working directory is empty; python3 is 3.9.6 at /usr/bin/python3.
- No existing converter or tooling in the directory to reuse.

## Technical Decisions

| Decision | Rationale |
|----------|-----------|
| `csv.DictReader` with `restval=""` | Handles short rows; missing cells become empty strings |
| Raise on rows with more fields than header | Silent truncation would lose data |
| Output to stdout by default, optional output path | Matches common Unix CLI behavior |

## Issues Encountered

| Issue | Resolution |
|-------|------------|
|       |            |

## Resources

- Python stdlib `csv`, `json`, `unittest`
