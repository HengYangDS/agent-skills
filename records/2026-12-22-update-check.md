# 2026-12-22: daily consistency findings and release-age check

The Hindsight daily audit (09:42 CST) forwarded the skill-consistency result: exit 2, 13 new findings, 9 accepted. All 13 new findings are `update_available` packages. This record reads each one against the host release-age rule and lists when it may enter the library.

Rule (decisions/2026-12-19-update-release-age.md): an upstream update enters the library once the package's newest upstream commit that touches its folder is older than the host release age, read with `mise settings get minimum_release_age` (24h on 2026-12-19). After an update the package's ledger rows return to pending until a real task passes at the new content.

Read 2026-12-22 12:03–12:12 CST from the Manager database (source revision, remote revision, subpath) and the GitHub commits API (newest commit touching the subpath at the remote revision).

| Package                   | Upstream and subpath                                                        | Library rev → remote rev | Newest folder commit (UTC) | Eligible (CST) | Ledger rows            |
| ------------------------- | --------------------------------------------------------------------------- | ------------------------ | -------------------------- | -------------- | ---------------------- |
| `open-code-review`        | alibaba/open-code-review `plugins/open-code-review/skills/open-code-review` | `8a616f4e` → `51bf5e25`  | 2026-12-21 09:45:46        | 12-22 17:46    | 3 passed               |
| `figma`                   | heygen-com/hyperframes `skills/figma`                                       | `0230f1d2` → `368cc090`  | 2026-12-21 11:38:36        | 12-22 19:38    | 3 passed               |
| `hyperframes-registry`    | heygen-com/hyperframes `skills/hyperframes-registry`                        | `0230f1d2` → `368cc090`  | 2026-12-21 11:38:36        | 12-22 19:38    | 3 passed               |
| `media-use`               | heygen-com/hyperframes `skills/media-use`                                   | `0230f1d2` → `368cc090`  | 2026-12-21 11:38:36        | 12-22 19:38    | none (withdrawn 12-21) |
| `remotion-to-hyperframes` | heygen-com/hyperframes `skills/remotion-to-hyperframes`                     | `0230f1d2` → `368cc090`  | 2026-12-21 11:38:36        | 12-22 19:38    | 3 passed               |
| `reverse-any-video`       | heygen-com/hyperframes `skills/reverse-any-video`                           | `0230f1d2` → `368cc090`  | 2026-12-21 11:38:36        | 12-22 19:38    | 3 passed               |
| `slideshow`               | heygen-com/hyperframes `skills/slideshow`                                   | `0230f1d2` → `368cc090`  | 2026-12-21 11:38:36        | 12-22 19:38    | 3 passed               |
| `style-sampling`          | heygen-com/hyperframes `skills/style-sampling`                              | `0230f1d2` → `368cc090`  | 2026-12-21 11:38:36        | 12-22 19:38    | 3 pending (Free plan)  |
| `remotion-best-practices` | remotion-dev/skills `skills/remotion-best-practices`                        | `5aa7ec5d` → `2d814248`  | 2026-12-21 15:11:14        | 12-22 23:11    | 3 passed               |
| `planning-with-files`     | OthmanAdi/planning-with-files `skills/planning-with-files`                  | `3cc19dff` → `c4f7d19c`  | 2026-12-21 17:06:50        | 12-23 01:07    | 3 passed               |
| `ui-ux-pro-max`           | nextlevelbuilder/ui-ux-pro-max-skill `.claude/skills/ui-ux-pro-max`         | `3e3f09bd` → `08bf7cb6`  | 2026-12-21 19:05:57        | 12-23 03:06    | 3 passed               |
| `evaluation-methodology`  | wshobson/agents `plugins/plugin-eval/skills/evaluation-methodology`         | `ec7a90c0` → `9b7e23a3`  | 2026-12-21 20:32:41        | 12-23 04:33    | 3 passed               |
| `cua-driver`              | trycua/cua `libs/cua-driver/rust/Skills/cua-driver`                         | `5a345cf2` → `b2006189`  | 2026-12-22 03:48:38        | 12-23 11:48    | 3 passed               |

## Result

At 12:12 CST none of the 13 is older than 24h, so none is eligible. The library, ledger rows and deployments were not changed. The seven heygen-com/hyperframes packages share the folder commit `fix(skills): keep the launcher rules reference inside each skill folder`; `hyperframes` and `hyperframes-cli` stay pinned to v0.10.49 and are not among the findings.

When a package becomes eligible, the same-day action is: `skills update <name>` (same-ID), rebind its three ledger rows to the new content hash (passed rows return to pending), rerun the real-task L2 rows, and record the result. If the Manager app updates a package earlier on its own, the rows become stale and the next daily check reports `evidence_expired`.
