# 2026-12-31: data-department-work pin moved to v11.4.0 and L2 rerun

## Pin

The guidelines repository published tag `v11.4.0` (commit
`83dfcf850fe12c2837865de20e1853eaedfe552d`, verified on the `github` remote).
Skills Manager already held the library content for it (content hash
`849402cf0eb0`, updated 00:57 CST), while `governance/intent.toml` pinned
`v11.2.0` at `983a4a6950b6`. The consistency check reported `pin_drift` and
three `evidence_expired` rows for the package. The owner asked to move the
pin to v11.4.0 and rerun its L2. The pin block now reads
`branch = "v11.4.0"`, `revision = "83dfcf850fe12c2837865de20e1853eaedfe552d"`,
`since = "2026-12-31"`.

## L2 rerun

The `data-department-work` case from `l2-20261229-ddwg-update` (unchanged; it
meets the 2026-12-29 acceptance rule) ran at the new content in
`skills-audit/l2-20261231-ddwg-update/`.

| Harness     | Result | Output                                |
| ----------- | ------ | ------------------------------------- |
| claude_code | passed | `out.md` 11,594 bytes (by a subagent) |
| codex       | passed | `out.md` 7,613 bytes                  |
| hermes      | passed | `out.md` 17,425 bytes                 |

The codex row needed host changes before it could run: codex's configured
endpoint `127.0.0.1:8792` was not listening, the responses proxy on
`127.0.0.1:8793` refused codex's lowercase `host:` header with 403
`local_client_required` (the proxy matches the `Host` header name
case-sensitively), and the row passed once codex was set to direct with
`aigw client edit codex --direct`. The host state is recorded in the
handover; the proxy defect belongs to the responses-proxy repository.

## Ledger

In `evals/evidence.json` the 3 `hengyangds--data-department-work` rows were
rebound to `849402cf0eb0`, `since` 2026-12-31, the 12-31 result path appended
to `evidence`, and a note updated. Ledger totals: 510 rows, 504 passed, 6
pending, 0 failed.
