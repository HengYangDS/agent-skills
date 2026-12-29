# 2026-12-29: data-department-work pin moved to v11.2.0 and L2 rerun

## Pin

The guidelines repository published tag `v11.2.0` (commit
`983a4a6950b6b5ef3f0464f1bf69e7e96e86d5ce`, verified on the `github` remote);
Skills Manager already held the library content for it (content hash
`669b2560867e`, updated 16:53 CST). `governance/intent.toml` pinned `v11.0.0`
at `362082c0f37c`, so the consistency check reported `pin_drift` and three
`evidence_expired` rows. The owner asked to move the pin to v11.2.0 and rerun
the L2 (「把 ddwg 的 pin 也移到 v11.2.0 并重跑它的 L2。」). The pin block now
reads `branch = "v11.2.0"`, `revision = "983a4a6950b6b5ef3f0464f1bf69e7e96e86d5ce"`,
`since = "2026-12-29"`.

## L2 rerun

The `data-department-work` case from `l2-20261225-wayfinder` (unchanged; it
meets the 2026-12-29 acceptance rule: `out.md` has content assertions) ran at
the new content in `skills-audit/l2-20261229-ddwg-update/`.

| Harness     | Result | Output                                |
| ----------- | ------ | ------------------------------------- |
| claude_code | passed | `out.md` 11,905 bytes (by a subagent) |
| codex       | passed | `out.md` 8,197 bytes                  |
| hermes      | passed | `out.md` 10,814 bytes                 |

## Ledger

In `evals/evidence.json` the 3 `hengyangds--data-department-work` rows were
rebound to `669b2560867e`, `since` 2026-12-29, the 12-29 result path appended
to `evidence`, and a note added. Ledger totals: 519 rows, 513 passed, 6
pending, 0 failed.
