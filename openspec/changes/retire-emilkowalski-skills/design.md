# Design: retire the three emilkowalski packages merged upstream

## Context

Upstream emilkowalski/skills commit `4d18fa4f08` (2026-12-25) and PR #78
(merged 2026-12-26) merged six animation skills into `emil-design-eng` and
`improve-animations`; the three library packages were left `source_gone` and
kept at the owner's 2026-12-28 word 「都先保留」. On 2026-12-30 the owner
researched the upstream refactor and said 「那就把这三个退役吧」.

## Goals / Non-Goals

**Goals:**

- Remove the three packages from the library and every harness, and remove
  their ledger rows and accepted findings.

**Non-Goals:**

- The two successor skills (`emil-design-eng`, `improve-animations`), which
  stay as they are.
- The six `source_gone` rows' earlier L2 result files, which stay in
  `skills-audit/` as history.

## Decisions

- Use the Manager's own `skills remove --yes` (dry-run first: `deleted: 3`),
  which removes the library copy, the three harness links and the DB row.
- Delete the 9 L2 rows (3 per package × 3 harnesses) from
  `evals/evidence.json` and the 3 accepted `update:...@*` entries from
  `tools/skills-consistency.json`; with the library names gone the entries
  would otherwise be reported as unseen.
- Recovery, if ever needed: the old content is in upstream git history at
  commit `82d613b2` (the recorded `source_revision`); the recorded content
  hashes were `12e7dd724465` (animate), `581d62355143`
  (find-animation-opportunities) and `5e8151b4d45d` (review-animations).

## Risks / Trade-offs

- Removal is not reversible through the Manager CLI alone; restoring means
  installing from upstream commit `82d613b2` again.

## Verification

- The three names are absent from `~/.claude/skills`, `~/.codex/skills`,
  `~/.hermes/skills`, the Manager DB, the Hermes enabled list and the codex
  prompt-input catalog.
- The unit suite passes, and the consistency check reports no new finding.
