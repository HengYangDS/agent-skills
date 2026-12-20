# Findings & Decisions

## Requirements

- CLI tool converting CSV to JSON.
- Tests included and passing.
- Planning files `task_plan.md`, `findings.md`, `progress.md` kept current in the work dir.
- Status note written to `out.md`.

## Research Findings

- Work directory was empty; Python 3.14.11 available as `python3`.
- `csv.DictReader` handles quoting, embedded commas/newlines, and headers natively.
- `DictReader`'s default `restkey` is `None`; `json.dumps` writes that as `"null"`. Passing `restkey="null"` keeps the Python result identical to the JSON output.

## Technical Decisions

| Decision | Rationale |
|----------|-----------|
| JSON output is an array of objects keyed by header row | Standard, round-trippable |
| Extra fields beyond headers go under key `"null"` | Shortcut: ragged rows are kept, not rejected; upgrade when strict input validation is needed |
| Missing trailing fields become `""` via `restval=""` | Predictable output shape |
| Empty input yields `[]` | Avoids special-casing; DictReader returns no rows |
| `--indent` defaults to 2, `-o` defaults to stdout | Usable defaults, no config file |
| `ensure_ascii=False` | Non-ASCII text stays readable in output |

## Issues Encountered

| Issue | Resolution |
|-------|------------|
| Extra-field key mismatch (`None` vs `"null"`) | Set `restkey="null"` in `convert()` |

## Resources

- Python `csv` module docs, `csv.DictReader`
- Skill: planning-with-files (templates under its `templates/` directory)
