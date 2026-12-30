## Why

On 2026-12-30 the daily consistency check of the Hindsight daily audit reported 9
`update` findings: 6 `update_available` and 3 `source_gone`. The owner said
「同意，做完全的修复优化」 in that session at 09:53 CST. The audit session refreshed
the 6 packages with `skills-manager-cli --json skills update` at 10:05–10:15 CST
(each upstream folder commit was younger than the 24 h release age; the eligible
times are in the record). Their content hashes changed, so the 14 L2 ledger rows
of the five deployed packages no longer match the library and the check reports
`evidence_expired` for each. The 3 `source_gone` packages are left as they are:
the owner said 「都先保留」 on 2026-12-28.

## What Changes

- Add the L2 rerun batch `skills-audit/l2-20261230-update/` with the five cases
  from their newest batches: `diagram-design`, `hermes-agent`,
  `planning-with-files` and `cua-driver` from `l2-20261229-update`, and
  `repo-cartographer` from `l2-20261223-update`.
- Rebind the 14 L2 rows in `evals/evidence.json` to the new content hashes,
  `since` 2026-12-30, and record the rerun results.
- Add `records/2026-12-30-update.md`.
- Add three `accepted` entries to `tools/skills-consistency.json` for the
  `source_gone` findings of `emilkowalski--animate`,
  `emilkowalski--find-animation-opportunities` and
  `emilkowalski--review-animations`, recording the owner's 2026-12-28
  「都先保留」 and the upstream merge (`4d18fa4f08`, 2026-12-25).

**BREAKING**: none. No standard or intent requirement changes; `.openspec.yaml`
sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`evals/evidence.json`, `skills-audit/l2-20261230-update/`,
`records/2026-12-30-update.md`, `tools/skills-consistency.json`.
