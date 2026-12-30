# 2026-12-30: retired the three emilkowalski packages merged upstream

## What happened

`emilkowalski--animate`, `emilkowalski--find-animation-opportunities` and
`emilkowalski--review-animations` had been `source_gone` since upstream
emilkowalski/skills commit `4d18fa4f08` (2026-12-25, PR #78 merged 2026-12-26)
merged six animation skills into two: `animate` into `emil-design-eng`;
`review-animations` and `find-animation-opportunities` into
`improve-animations` (`review` and `find` ways; README "Updating from an
earlier version"). Earlier on 2026-12-30 they were recorded as accepted
(`records/2026-12-30-update.md`). After the owner asked to research the
upstream and heard the refactor, they said 「那就把这三个退役吧」 at 12:16 CST.

## Removal at 12:17 CST

`skills-manager-cli --json skills remove emilkowalski--animate
emilkowalski--find-animation-opportunities emilkowalski--review-animations --dry-run`
reported `deleted: 3`; the same without `--dry-run`, with `--yes`, returned
`ok: true, deleted: 3, failed: []`. Afterwards the three names are absent from
`~/.claude/skills`, `~/.codex/skills`, `~/.hermes/skills`, the Manager DB
(`skills` 226 → 223 rows, no leftover `skill_targets`), the Hermes enabled list
and the codex `debug prompt-input` catalog.

The two successors `emilkowalski--emil-design-eng` and
`emilkowalski--improve-animations` stay in the library; they were updated on
2026-12-28 and passed L2.

## Ledger and config

`evals/evidence.json`: the 9 L2 rows of the three packages were deleted
(519 → 510 rows; 504 passed, 6 pending, 0 failed).
`tools/skills-consistency.json`: the 3 accepted entries
`update:emilkowalski--animate@*`, `update:emilkowalski--find-animation-opportunities@*`,
`update:emilkowalski--review-animations@*` were removed (13 → 10 accepted).

## Recovery

The old content is in upstream git history at commit `82d613b2`, the
`source_revision` the three library entries recorded. The content hashes at
removal were `12e7dd724465` (animate), `581d62355143`
(find-animation-opportunities) and `5e8151b4d45d` (review-animations).

## Not proved

- The Manager CLI has no undo; restoring would mean installing from upstream
  commit `82d613b2` again and was not rehearsed.
