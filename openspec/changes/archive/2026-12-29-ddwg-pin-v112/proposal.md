## Why

On 2026-12-29 the consistency check reported `pin_drift` for
`hengyangds--data-department-work`: the library is at tag `v11.2.0`
(commit `983a4a6950b6`, content hash `669b2560867e`, updated 16:53 CST),
while `governance/intent.toml` pins `v11.0.0` at `362082c0f37c`. Its three
L2 ledger rows, recorded at `5a2e98e46037`, no longer match the library and
are reported `evidence_expired`. The owner asked to move the pin to v11.2.0
and rerun its L2 (「把 ddwg 的 pin 也移到 v11.2.0 并重跑它的 L2。」).

## What Changes

- Move the `hengyangds--data-department-work` pin in `governance/intent.toml`
  to branch `v11.2.0`, revision `983a4a6950b6b5ef3f0464f1bf69e7e96e86d5ce`,
  `since` 2026-12-29.
- Add the L2 rerun batch `skills-audit/l2-20261229-ddwg-update/` with the
  case last used in `l2-20261225-wayfinder` (it meets the 2026-12-29
  acceptance rule unchanged).
- Rebind the 3 L2 rows in `evals/evidence.json` to the new content hash,
  `since` 2026-12-29, and record the rerun results.
- Add `records/2026-12-29-ddwg-update.md`.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`governance/intent.toml`, `evals/evidence.json`,
`skills-audit/l2-20261229-ddwg-update/`, `records/2026-12-29-ddwg-update.md`.
