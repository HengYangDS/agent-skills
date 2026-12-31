# Design: move the data-department-work pin to v11.4.0 and rerun its L2

## Context

The ddwg guidelines repository published tag `v11.4.0` (commit
`83dfcf850fe12c2837865de20e1853eaedfe552d` on
`github.com/HengYangDS/data-department-work-guidelines`, verified with
`git ls-remote` and `git rev-parse v11.4.0^{}`). Skills Manager already holds
the library content for `v11.4.0` (content hash `849402cf0eb0`, updated 00:57
CST). `governance/intent.toml` still pins `v11.2.0` at `983a4a69`, so the
consistency check reports `pin_drift` and three `evidence_expired` rows.

## Goals / Non-Goals

**Goals:**

- Pin `hengyangds--data-department-work` at `v11.4.0`.
- Judge the 3 L2 rows at the new content hash and rebind them.

**Non-Goals:**

- Any other package or pin.
- Changing the ddwg case or the skill package.

## Decisions

- The pin keeps the existing block shape: `branch = "v11.4.0"`,
  `revision = "83dfcf850fe12c2837865de20e1853eaedfe552d"`,
  `since = "2026-12-31"`.
- The L2 case is copied unchanged from `l2-20261229-ddwg-update`; it passes
  the 2026-12-29 acceptance rule.
- Run the three harnesses the ledger rows name: claude_code by a
  general-purpose subagent judged with `judge-claude`; codex and hermes
  through `l2_runner.py`.

## Risks / Trade-offs

- The codex CLI's endpoint depends on host proxy state; the run recorded
  here used direct mode, so the row proves the skill under codex, not the
  proxy path.
