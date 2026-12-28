## Why

On 2026-12-28 the daily audit reported 40 `update_available` skills. The owner asked
for the updates in batches. 36 skills were updated to their upstream head with
`skills-manager-cli --json skills update`; 3 (`emilkowalski--animate`,
`emilkowalski--find-animation-opportunities`, `emilkowalski--review-animations`)
are `source_gone` upstream and `tt-a1i--archify` was held back by
`held_back_removals`, all four kept as the owner directed. The content hash of 12
updated packages changed, so their 31 L2 rows in `evals/evidence.json` no longer
match the library and the consistency check reports `evidence_expired`.

## What Changes

- Rebind the 31 L2 rows of the 12 updated packages in `evals/evidence.json` to the
  new content hashes, `since` 2026-12-28, and record the rerun results.
- Add the L2 rerun batch `skills-audit/l2-20261228-update/` (same cases and runner
  as the earlier update batches).
- Add `records/2026-12-28-update.md` with the update list and the rerun results.

**BREAKING**: none. No standard or intent requirement changes; `.openspec.yaml`
sets `skip_specs: true`.

Out of scope: the `pin_drift` for `hengyangds--data-department-work` (its pin
still names the pre-rewrite v11.0.0 commit), the three `source_gone` skills and
`tt-a1i--archify`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`evals/evidence.json`, `skills-audit/l2-20261228-update/`, `records/2026-12-28-update.md`.
