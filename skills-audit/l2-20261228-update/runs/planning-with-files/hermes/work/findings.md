# Findings & Decisions

## Requirements
- CLI tool that converts CSV to JSON.
- Tests included; they must be runnable and pass.
- Planning files `task_plan.md`, `findings.md`, `progress.md` live in the current directory.
- Status note written to `out.md`.
- Scope for this turn: create planning files, complete Phase 1, report status.

## Research Findings
- Current directory is empty (checked 2026-12-28); `resolve-plan-dir.sh` returned empty, so this is a legacy root-level plan.
- `init-session.sh` with no arguments created the three root-level planning files (template: default).
- Python 3 is available on the host; no third-party packages needed for CSV or JSON.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Python 3 stdlib only | `csv` and `json` handle quoting, escapes, and unicode without dependencies |
| Array of objects keyed by header row | Standard, predictable JSON shape for headed CSV |
| Output to stdout unless OUTPUT path given | Supports pipes and files with one minimal interface |
| Read with `utf-8-sig`, write with `ensure_ascii=False` | Handles BOM input and keeps non-ASCII text readable |

## Issues Encountered
| Issue | Resolution |
|-------|------------|
| `PWF_SKILL_DIR=... cmd "$PWF_SKILL_DIR/..."` expanded empty | Invoked the script by absolute path |

## Resources
- Skill scripts: `/Users/yheng/.hermes/skills/othmanadi--planning-with-files/scripts/`
- Python docs: `csv` module (RFC 4180 dialect), `json` module
