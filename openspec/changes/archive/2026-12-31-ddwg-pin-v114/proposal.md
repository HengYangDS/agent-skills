## Why

On 2026-12-31 the consistency check reported `pin_drift` for
`hengyangds--data-department-work`: the library is at tag `v11.4.0`
(commit `83dfcf850fe1`, content hash `849402cf0eb0`, updated 00:57 CST),
while `governance/intent.toml` pins `v11.2.0` at `983a4a6950b6`. Its three
L2 ledger rows, recorded at `669b2560867e`, no longer match the library and
are reported `evidence_expired`. The owner asked to move the pin and rerun
its L2.

## What Changes

- Move the `hengyangds--data-department-work` pin in `governance/intent.toml`
  to branch `v11.4.0`, revision `83dfcf850fe12c2837865de20e1853eaedfe552d`,
  `since` 2026-12-31.
- Add the L2 rerun batch `skills-audit/l2-20261231-ddwg-update/` with the
  case from `l2-20261229-ddwg-update` (unchanged).
- Rebind the 3 L2 rows in `evals/evidence.json` to the new content hash,
  `since` 2026-12-31, and record the rerun results.
- Add `records/2026-12-31-ddwg-update.md`.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`governance/intent.toml`, `evals/evidence.json`,
`skills-audit/l2-20261231-ddwg-update/`, `records/2026-12-31-ddwg-update.md`.
