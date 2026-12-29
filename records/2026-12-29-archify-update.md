# 2026-12-29: archify update at 18:15 and L2 rerun of its three rows

## Update

On 2026-12-29 the owner asked to update `tt-a1i--archify` together with
`heygen-com--media-use` and `nousresearch--grounded-citations`; the latter
two were already `up_to_date` (11:47 and 12:04). archify's update was held
back by Skills Manager because the new upstream revision removes 7 old paths
(`examples/locales/fr.partial.json`,
`modules/code-analysis/extract/shared/semantics.mjs`,
`modules/code-analysis/extract/shared/source-range.mjs`,
`modules/code-analysis/lib/duplicates.mjs`,
`modules/code-analysis/test/fixtures/jsx-project/`,
`renderers/architecture/labels.mjs`, `story/vendor/`). The 14 files under
them were verified byte-identical to the old upstream commit `61a8366a`
before removal; the owner confirmed removing them. After removal
`skills update tt-a1i--archify` refreshed the library to upstream `4e9bcf34`
(content hash `d7a4e6b22358`) at 18:15 CST. The three harness deployments are
symlinks to the library copy and follow it.

## L2 rerun

The archify case from `l2-20261225-wayfinder` (unchanged; it meets the
2026-12-29 acceptance rule: `contains` names `<svg` and `postgres|queue|api`,
and the skill's `assets/template.html` is 802,515 bytes) ran at the new
content in `skills-audit/l2-20261229-archify-update/`.

| Harness     | Result | Output                                                    |
| ----------- | ------ | --------------------------------------------------------- |
| claude_code | passed | `web-app-architecture.html` 866,335 bytes (by a subagent) |
| codex       | passed | `architecture.html` 867,412 bytes                         |
| hermes      | passed | `architecture-payments.html` 865,381 bytes                |

## Ledger

In `evals/evidence.json` the 3 `tt-a1i--archify` rows were rebound to
`d7a4e6b22358`, `since` 2026-12-29, the 12-29 result path appended to
`evidence`, and a note added. Ledger totals: 519 rows, 513 passed, 6 pending,
0 failed.
