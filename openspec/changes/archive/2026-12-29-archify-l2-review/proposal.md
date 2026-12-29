## Why

On 2026-12-29 the owner asked to update `tt-a1i--archify` along with
`heygen-com--media-use` and `nousresearch--grounded-citations`
(「archify, media-use, grounded-citations 都更新下」). archify's update was
held back because the new upstream revision removes 7 old paths; the owner
confirmed removing them, and the library was refreshed to `4e9bcf34`
(content hash `d7a4e6b22358`) at 18:15 CST. Its 3 L2 ledger rows, recorded at
`a6db1719932f`, no longer match the library and the consistency check
reports `evidence_expired` for each. The owner asked to rerun and rebind them
(「重跑并重绑」).

## What Changes

- Add the L2 rerun batch `skills-audit/l2-20261229-archify-update/` with the
  archify case last used in `l2-20261225-wayfinder` (it meets the 2026-12-29
  acceptance rule unchanged).
- Rebind the 3 L2 rows in `evals/evidence.json` to the new content hash,
  `since` 2026-12-29, and record the rerun results.
- Add `records/2026-12-29-archify-update.md`.

**BREAKING**: none. No standard or intent requirement changes; `.openspec.yaml`
sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`evals/evidence.json`, `skills-audit/l2-20261229-archify-update/`,
`records/2026-12-29-archify-update.md`.
