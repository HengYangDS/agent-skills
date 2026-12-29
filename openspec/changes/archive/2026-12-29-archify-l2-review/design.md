# Design: archify L2 rerun after the 18:15 update

## Context

`tt-a1i--archify` is deployed to claude_code, codex and hermes as symlinks to
the library package. The library was refreshed to upstream `4e9bcf34` on
2026-12-29 18:15 CST after the owner confirmed removing 7 old paths that the
new revision no longer ships. The archify case in
`l2-20261225-wayfinder` (`glob: **/*.html`, `min_bytes: 5000`, `contains`
`<svg` and `postgres|queue|api`) meets the 2026-12-29 acceptance rule as it
is: it has content assertions, and the skill's `assets/template.html` is
802,515 bytes, above the floor.

## Goals / Non-Goals

**Goals:**

- Judge the 3 archify rows at the new content hash and rebind them.

**Non-Goals:**

- The `hengyangds--data-department-work` pin drift and its expired rows,
  which the owner has not asked to handle.
- Changing the archify case or any skill package.

## Decisions

- Copy the archify case unchanged from `l2-20261225-wayfinder`; it passes
  `rule_violations` and `template_violations` of the 2026-12-29 rule.
- Run the same three harnesses as the ledger rows: claude_code by a
  general-purpose subagent judged with `judge-claude`, codex and hermes
  through `l2_runner.py`.
- Rebind the rows to `d7a4e6b22358…`, `since` 2026-12-29, with the new batch
  result path appended to `evidence`.

## Risks / Trade-offs

- The archify skill is large (modules, renderers, story) and its task may
  take long on each harness; a timeout or a non-selected skill is recorded as
  it comes and handled by the usual named rerun.

## Verification

- The unit suite passes, including the committed-cases check over the new
  batch.
- `ethos prove --full --execute` on the lane head proves the change.
