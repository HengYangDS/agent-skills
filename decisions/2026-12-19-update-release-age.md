# Upstream Skill updates wait for the host's release age

- Date: 2026-12-19
- Decided by: the side session "SKILLS 管理", under the owner's delegation to
  proceed on its own, applying the owner's rule of 2026-11-19 「全局性地，把所有工具更新等待时间，从 72h 改为 24h」
  (`agentic-workstation-notes/owner-words.md`). The owner can reverse it.
- Scope: `STANDARD.md` sync rule 5, how this session applies library
  updates, and how an update rebinds the package's ledger rows.

## Decision

An upstream update enters the library once the package's latest upstream
change (the newest commit that touches its folder) is older than the host's
release age, read with `mise settings get minimum_release_age` (24h on
2026-12-19). A local source is not aged here. After an update the package's
rows in `evals/evidence.json` bind to the new content hash: a pending row
stays pending, and a passed or failed row returns to pending until a real
task passes at the new content.

## Reason

The release age is the host's single supply-chain waiting period and the
owner set it for every tool update; the host's upgrade inventory need in
`agentic-workstation-notes/tool-selection.md` already lists agent Skills
among the candidates judged by it. Library packages carry executable parts
(archify ships 119 new `.mjs` files in v3.4.0, planning-with-files changes
hook scripts), so they take the same window. Before this decision, updates
were applied on the day the Manager reported them (2026-12-16 and 12-17).

## Not changed

The Skills Manager desktop app still applies updates by itself
(`records/2026-12-17-retrospective.md`, `records/2026-12-18-retrospective.md`
item 5), whatever this rule says; this rule binds this session's updates only,
and the daily check reports the app's as `evidence_expired`. On 2026-12-21 the
owner decided not to bring the app's auto-updates into this wait (「不纳入」,
answering the question put in the side session "SKILLS 管理").

## Evidence

`records/2026-12-19-update-batch.md`.
