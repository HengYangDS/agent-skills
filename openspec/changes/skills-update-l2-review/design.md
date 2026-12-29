# Design: re-review of the 2026-12-29 11:47 external update round

## Context

The round ran 11:47:31–12:29:16 CST through Skills Manager (audit_log `update`
rows): 58 succeeded and 22 failed. Ten packages changed content:
`trycua--cua-driver`, `cathrynlavery--diagram-design`, `heygen-com--media-use`,
`heygen-com--remotion-to-hyperframes`, `mohitagw15856--risk-register`,
`nousresearch--grounded-citations`, `nousresearch--hermes-agent`,
`nousresearch--pdf`, `othmanadi--planning-with-files`,
`remotion-dev--remotion-best-practices`. `tt-a1i--archify` stayed
`update_available` (held back, would remove 7 paths). The 22 failures were
"Skill changed while preparing the update" and one busy lock; every one of
those packages is now `up_to_date`.

Of the ten, eight have L2 rows in `evals/evidence.json` (21 rows across
claude_code, codex, hermes). `heygen-com--media-use` is not deployed and has
no rows; `nousresearch--grounded-citations` is a candidate, not deployed.

## Goals / Non-Goals

**Goals:**

- Judge the 21 rows at the new content hashes and rebind them.
- Bring the two cases that break the 2026-12-29 acceptance rule into line.
- Record the round's audit summary and the rerun results.

**Non-Goals:**

- Changing the 2026-12-28 batch, its cases or its ledger history.
- Touching `tt-a1i--archify` (kept as the owner directed), the three
  `source_gone` packages, `media-use` or `grounded-citations`.
- Editing any skill package.

## Decisions

- Cases for six packages are copied unchanged from the latest batch that ran
  them (`l2-20261228-update` for five, `l2-20261225-wayfinder` for
  remotion-best-practices, remotion-to-hyperframes and risk-register).
- diagram-design under the new rule: `contains` names the request's nodes
  (`<svg`, gateway, orders, search, PostgreSQL, Elasticsearch), `min_bytes`
  drops to 1000 (below the smallest shipped template, 4,075 bytes), and `runs`
  executes the skill's own `scripts/self_check.py` (without `--offline`, as
  the skill's step 5 states) on every HTML file in the work directory through
  `cwd: skill`. The `--offline` flag was rejected because the skill's own
  templates load Google Fonts and claude_code and hermes copied them; the
  skill's documented check accepts those.
- planning-with-files: the four file checks keep their `min_bytes` and gain
  content assertions drawn from the prompt and the earlier outputs (CSV and
  JSON for the plan, findings and status note; a phase or step word for
  progress).
- The ledger rows keep their `since` as 2026-12-29 and carry the new batch
  results as evidence.

## Risks / Trade-offs

- The rewritten diagram-design case is looser than the 12-28 one on size and
  stricter on content; codex's 12-28 output would pass it. That is the intent
  of the new rule, and the 12-28 failed row stays as recorded history.
- `runs` depends on `python3` and the skill package in the Manager library on
  this host; the runner reports a missing skill directory as a failure.

## Verification

- The unit suite passes, including the committed-cases check over the new
  batch.
- `ethos prove --full --execute` on the lane head proves the change.
