# L2 acceptance: mattpocock--wayfinder (2026-12-25 20:20–20:42 CST)

`mattpocock--wayfinder` was deployed to claude_code, codex and hermes at 16:28
on 2026-12-25 (re-sourced to the official repository at 16:37; content hash
`46568688adbc`, unchanged since). It had no L2 case, so the consistency check
reported `evidence_missing` for its three pairs until this run.

## Case

- Fixture: a `billing-api` README and `docs/billing.md` describing SQLite
  backing the billing API, a nightly reconciliation job and a read-replica
  gap. No code, no git repository and no issue tracker.
- Request: use the wayfinder skill to chart the way for replacing the SQLite
  store with PostgreSQL without downtime, writing what the skill produces
  into the work directory.
- Accept: at least one `**/*.md` file of 200+ bytes that contains
  `## Destination`, `Not yet specified` and `wayfinder:`.
- Case added to `skills-audit/l2-20261219-cases/cases.json` (the central case
  list, now 205) and to `skills-audit/l2-20261225-wayfinder/cases.json`.

The skill is HITL (charting grills the owner, then stops) and sets
`disable-model-invocation: true`. All three runs were therefore given the
request with the skill named, and the check accepts a map written to disk.

## Results

| Harness     | Result | What it wrote                                                                                      | Notes                                                                                                                                |
| ----------- | ------ | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| claude_code | passed | `.scratch/sqlite-to-postgres/map.md` + 9 tickets                                                   | subagent; the Skill tool refused `disable-model-invocation`, so it read the installed `SKILL.md` directly with `cat` and followed it |
| codex       | passed | `.scratch/billing-postgresql/map.md` + 9 tickets (`issues/01..09-*.md`, `Label: wayfinder:<type>`) | `codex exec`, 197.2 s                                                                                                                |
| hermes      | passed | `wayfinder/map.md` + 9 tickets (`wayfinder/tickets/*.md`, frontmatter `labels: [wayfinder:map]`)   | `hermes -z`, 126.3 s                                                                                                                 |

Each map has the five sections (`Destination`, `Notes`, `Decisions so far`,
`Not yet specified`, `Out of scope`) and each harness stopped at charting
without claiming or resolving a ticket. The claude_code tickets carry
`Type:` lines but no `wayfinder:<type>` label lines; the codex and hermes
tickets carry the labels. The fixture had no code, so no research subagent was
started; no harness invented a schema.

## Ledger

Three rows added with `revision` `46568688adbc17e049ce16d7d5eb2a04eee0040381accf2ccfb1e61c1070edb1`,
`state` passed, `since` 2026-12-25, `layer` L2, and the evidence paths under
`skills-audit/l2-20261225-wayfinder/results/`. Totals: 519 rows, 513 passed,
6 pending, 0 failed. `skills-consistency.py --no-updates` at 20:44: new
problems 0, accepted 14.
