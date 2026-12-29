# Design: move the data-department-work pin to v11.2.0 and rerun its L2

## Context

The ddwg guidelines repository published tag `v11.2.0` (commit
`983a4a6950b6b5ef3f0464f1bf69e7e96e86d5ce` on
`github.com/HengYangDS/data-department-work-guidelines`, verified with
`git ls-remote --tags github`). Skills Manager already holds the library
content for `v11.2.0` (content hash `669b2560867e`, updated 16:53 CST).
`governance/intent.toml` still pins `v11.0.0` at `362082c0f37c`, so the
consistency check reports `pin_drift` and three `evidence_expired` rows for
the package.

## Goals / Non-Goals

**Goals:**

- Pin `hengyangds--data-department-work` at `v11.2.0`.
- Judge the 3 L2 rows at the new content hash and rebind them.

**Non-Goals:**

- Any other package or pin.
- Changing the ddwg case or the skill package.

## Decisions

- The pin keeps the existing block shape: `branch = "v11.2.0"`,
  `revision = "983a4a6950b6b5ef3f0464f1bf69e7e96e86d5ce"`,
  `since = "2026-12-29"`.
- The L2 case is copied unchanged from `l2-20261225-wayfinder`; it passes
  `rule_violations` and `template_violations` of the 2026-12-29 rule.
- Run the three harnesses the ledger rows name (claude_code by a
  general-purpose subagent judged with `judge-claude`; codex and hermes
  through `l2_runner.py`), then rebind the rows to `669b2560867e…`,
  `since` 2026-12-29.

## Risks / Trade-offs

- The pin and the ledger live in one Change so the pin, the ledger and the
  record land together; if a harness does not select the skill, the usual
  named rerun applies.

## Verification

- `python3.14 -I -B tools/skills-consistency.py --no-updates --json` reports
  no `pin_drift` and no `evidence_expired` for the package.
- The unit suite passes, including the committed-cases check over the new
  batch.
- `ethos prove --full --execute` on the lane head proves the change.
