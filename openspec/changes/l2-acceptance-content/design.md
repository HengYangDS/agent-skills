# Design: content-anchored L2 acceptance

## Context

`skills-audit/l2_runner.py` judges each case's `accept` spec: per-file checks
(`files`, `also`: `min_bytes`, `magic`, `contains`, `not_contains`), a `glob`
branch (`min_bytes` plus `contains`, `min_count`), a `zip` branch and git
checks. Across the committed batches, 3,048 file specs and 343 accept specs
carry `min_bytes`; 34 accept specs use `glob` with `min_bytes` and no
`contains`. The diagram-design case of `l2-20261228-update` is
`glob: **/*.html`, `min_bytes: 5000`, `contains: ["(?i)<svg",
"(?i)gateway|orders|search"]`. The skill ships `assets/template.html`
(4,197 bytes at the time of the run) and a validator `scripts/self_check.py`.

## Goals / Non-Goals

**Goals:**

- A case in a batch dated 2026-12-29 or later cannot judge completeness by a
  byte floor alone, and its floor cannot exceed the smallest template the
  skill ships for that deliverable.
- A skill's own validator can be the case's primary criterion through
  `runs`.
- A failed check names the actual bytes and every unmatched `contains`
  pattern.
- A unit test refuses a committed case that breaks the rule.

**Non-Goals:**

- Changing the diagram-design case or its failed ledger row.
- Re-judging or editing earlier batches.
- Changing any skill package or reporting upstream.

## Decisions

- The rule is dated 2026-12-29 and the test reads the date from the batch
  directory name (`skills-audit/l2-YYYYMMDD-…`). Batches before that date
  stay as recorded; the diagram-design case is one of them and stays
  unchanged as the owner decided.
- `runs` is a list of `{"argv": [...], "cwd": "work" | "skill"}` entries.
  `{work}` in an argument is replaced by the work directory. The skill
  directory is the Manager library package whose name is the package or ends
  in `--<package>`. Exit 0 passes; any other exit fails with the last output
  line.
- `check_file` and the `glob` branch report the byte count and the unmatched
  patterns. The verdict logic is unchanged, so existing results still judge
  the same way.
- Derived Measures And Protected Outcomes: the protected outcome is a
  deliverable that holds what the request asks for. Its measure is the
  content assertion (`contains`, `xml_contains` or `runs`). `min_bytes`
  keeps only the narrower outcome "not an empty or stub file", so it may not
  stand alone and may not exceed the smallest template the skill ships for
  that deliverable (diagram-design on 2026-12-29: `assets/template-dark.html`
  4,075 bytes, `assets/template.html` 4,197 bytes). A byte count
  cannot show completeness, which is why it no longer decides it.

## Risks / Trade-offs

- A skill's validator may need a tool the host lacks (for diagram-design,
  Playwright for `export_png.py`); a case that lists it in `runs` then fails
  on the validator. That is the honest result of an automated check; the
  case may omit `runs` and keep content assertions instead.
- The template bound is checked only when the Manager library is readable on
  the host; elsewhere the unit test checks the content-assertion rule alone.
- Earlier batches keep size-only floors; they are history and are not
  re-judged.

## Verification

- `python3.14 -I -B -m unittest discover -s tools -p 'test_*.py'` passes.
- `ethos prove --full --execute` on the lane head proves the change.
