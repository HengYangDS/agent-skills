# 2026-12-24: daily consistency findings and release-age check

The Hindsight daily audit (09:40 CST) reported six `update_available` packages
in the skill-consistency result; the 工具链管理 session forwarded them here. This
record reads each one against the host release-age rule and lists when it may
enter the library.

Rule (`decisions/2026-12-19-update-release-age.md`): an upstream update enters
the library once the package's newest upstream commit that touches its folder is
older than the host release age, read with `mise settings get minimum_release_age`
(24h on 2026-12-19). After an update the package's ledger rows return to pending
until a real task passes at the new content.

Read 2026-12-24 09:57–10:02 CST from the Manager database (source revision,
remote revision, subpath) and the GitHub commits API (newest commit touching the
subpath at the remote revision).

| Package                     | Upstream and subpath                                                                 | Library rev → remote rev | Newest folder commit (UTC) | Eligible (CST) | Ledger rows |
| --------------------------- | ------------------------------------------------------------------------------------ | ------------------------ | -------------------------- | -------------- | ----------- |
| `open-code-review`          | alibaba/open-code-review `plugins/open-code-review/skills/open-code-review`          | `b4f617a6` → `a5f10efa`  | 2026-12-23 06:40:35        | 12-24 14:40    | 3 passed    |
| `ui-ux-pro-max`             | nextlevelbuilder/ui-ux-pro-max-skill `.claude/skills/ui-ux-pro-max`                  | `da1055ec` → `96cb3933`  | 2026-12-23 07:04:49        | 12-24 15:04    | 3 passed    |
| `open-code-review-delegate` | alibaba/open-code-review `plugins/open-code-review/skills/open-code-review-delegate` | `b4f617a6` → `a5f10efa`  | 2026-12-23 07:08:08        | 12-24 15:08    | 3 passed    |
| `domain-modeling`           | mattpocock/skills `skills/engineering/domain-modeling`                               | `6634aff3` → `688f28b1`  | 2026-12-23 12:04:23        | 12-24 20:04    | 3 passed    |
| `answer-me-with-html`       | QingYunA/answer-me-with-html `skills/answer-me-with-html`                            | `2025df59` → `c6865954`  | 2026-12-23 15:24:20        | 12-24 23:24    | 3 passed    |
| `cua-driver`                | trycua/cua `libs/cua-driver/rust/Skills/cua-driver`                                  | `a3ef5927` → `45673f89`  | 2026-12-23 23:30:57        | 12-25 07:30    | 3 passed    |

## Result

At 09:57 CST none of the six is older than 24h, so none is eligible. The
library, ledger rows and deployments were not changed. `open-code-review` and
`open-code-review-delegate` share the remote revision `a5f10efa1469` (same
repository). The Manager app had not updated any of them before this check.

When a package becomes eligible, the same-day action is: `skills update <name>`
(same-ID), rebind its three ledger rows to the new content hash (passed rows
return to pending), rerun the real-task L2 rows, and record the result. If the
Manager app updates a package earlier on its own, the rows become stale and the
next daily check reports `evidence_expired`.
