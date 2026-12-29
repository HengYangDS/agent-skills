## Why

An external Skills Manager update round on 2026-12-29 11:47–12:29 CST changed the
content of 10 library packages. Eight of them have L2 ledger rows; their 21 rows
no longer match the library content and the consistency check reports
`evidence_expired` for each. The owner asked on 2026-12-29 to re-review that
round (「把 11:47 那轮外部更新重新审一遍」).

Two of the eight cases must be rewritten to meet the acceptance rule that
landed on 2026-12-29 (ff042a6): the diagram-design case's `min_bytes: 5000`
exceeds the skill's smallest shipped template (4,075 bytes) and the
planning-with-files case has four size-only file checks. The owner chose to
rewrite them under the new rule and rerun (「按新规则重写并重跑」).

## What Changes

- Add the L2 rerun batch `skills-audit/l2-20261229-update/` with the cases of the
  eight changed packages: six copied as last used, diagram-design and
  planning-with-files rewritten under the 2026-12-29 acceptance rule.
- Rebind the 21 L2 rows in `evals/evidence.json` to the new content hashes,
  `since` 2026-12-29, and record the rerun results.
- Add `records/2026-12-29-update.md` with the round's audit summary and the
  rerun results.

**BREAKING**: none. No standard or intent requirement changes; `.openspec.yaml`
sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`evals/evidence.json`, `skills-audit/l2-20261229-update/`,
`records/2026-12-29-update.md`.
