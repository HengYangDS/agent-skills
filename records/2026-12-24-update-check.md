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

## Updates at 15:31 CST

At 15:30 CST the owner's 「到期的先更新」 was carried out for the packages whose
folder commit had passed 24 hours. Read again just before the update:

- `open-code-review` and `open-code-review-delegate` were eligible. Their
  upstream remote head had moved past the morning's `a5f10efa` to
  `49033af08d48`, so the CLI update took `49033af08d48`.
- `ui-ux-pro-max` was eligible on the morning reading (`96cb3933`, folder
  commit 2026-12-23 07:04:49 UTC), but the upstream pushed `ac914674f1`
  (folder commit 2026-12-24 07:07:32 UTC) at 15:07 CST, which resets its
  eligibility to 12-25 15:07 CST. It was not updated; the Manager database
  still shows remote `96cb3933` from the morning check.

Both packages were updated with `skills-manager-cli --json skills update
<name>` (same-ID; `refreshed: true`, `update_status: up_to_date`).

| Package                     | Source revision before → after | Content hash before → after     | Ledger rows |
| --------------------------- | ------------------------------ | ------------------------------- | ----------- |
| `open-code-review`          | `b4f617a6` → `49033af08d48`    | `12b2b5368112` → `d06e18d66304` | 3 passed    |
| `open-code-review-delegate` | `b4f617a6` → `49033af08d48`    | `0d21bc006720` → `9104df24df7c` | 3 passed    |

## L2 rerun at the new contents

Both packages were rerun at the new content across the three harnesses with the
same cases and runner as before, archived in
`skills-audit/l2-20261224-update/`.

| Row                                       | Result | Notes                                                    |
| ----------------------------------------- | ------ | -------------------------------------------------------- |
| `open-code-review` / claude_code          | passed | out.md (5,616 bytes); subagent also wrote `ocr_out.json` |
| `open-code-review` / codex                | passed | 94.0 s, out.md (3,654 bytes)                             |
| `open-code-review` / hermes               | passed | 72.2 s, out.md (4,546 bytes)                             |
| `open-code-review-delegate` / claude_code | passed | out.md (1,469 bytes)                                     |
| `open-code-review-delegate` / codex       | passed | 39.1 s, out.md (1,045 bytes)                             |
| `open-code-review-delegate` / hermes      | passed | 26.2 s, out.md (911 bytes)                               |

## Ledger at 15:38 CST

In `evals/evidence.json` the six rows of the two packages were rebound to the
new content hashes, `since` 2026-12-24, the 12-24 result paths appended to
`evidence`, and the note "passed at the earlier contents and again after the
15:31 update on 2026-12-24" (with the claude_code-subagent suffix on the two
claude_code rows). Ledger totals: 516 rows, 510 passed, 6 pending, 0 failed.

## Remaining eligibility

| Package               | Eligible (CST) |
| --------------------- | -------------- |
| `domain-modeling`     | 12-24 20:04    |
| `answer-me-with-html` | 12-24 23:24    |
| `cua-driver`          | 12-25 07:30    |
| `ui-ux-pro-max`       | 12-25 15:07    |

## Not proved

- No byte-level compare of the new library copies with upstream trees; the
  Manager recorded `source_revision` equal to `remote_revision` and
  `refreshed: true`.
- The claude_code `open-code-review` subagent left OCR session artifacts in
  `~/.opencodereview/sessions/`, outside the archived work directory.

## Update at 20:04 CST: domain-modeling

At 20:04 CST the newest upstream commit touching
`mattpocock/skills` `skills/engineering/domain-modeling` was `9ea1c1c10c8c`
(2026-12-23 12:04:23 UTC, 24.01 h old), so the package was eligible. Updated
with `skills-manager-cli --json skills update domain-modeling` (same-ID;
`refreshed: true`, `update_status: up_to_date`).

| Package           | Source revision before → after | Content hash before → after     | Ledger rows |
| ----------------- | ------------------------------ | ------------------------------- | ----------- |
| `domain-modeling` | `6634aff3` → `688f28b1fffc`    | `6e38c158a1db` → `45dbfa0a42fb` | 3 passed    |

The three rows were rerun at the new content, archived in
`skills-audit/l2-20261224-domain-modeling/`: claude_code (subagent, GLOSSARY.md
1,094 bytes), codex (31.4 s, 492 bytes) and hermes (38.3 s, 1,467 bytes) all
passed on the first attempt. In `evals/evidence.json` the three rows were
rebound to the new content hash, `since` 2026-12-24, the 12-24 result paths
appended, with the note "passed at the earlier contents and again after the
20:04 update on 2026-12-24" (claude_code row with the subagent suffix). Ledger
totals: 516 rows, 510 passed, 6 pending, 0 failed.

## Owner instruction at 22:34 CST: cua-driver with answer-me-with-html at 23:24

In answer to the question whether `cua-driver` should be updated early together
with `answer-me-with-html`, the owner said 「等到 23:24 一并跑就行」 (2026-12-24
22:34 CST). Both packages will be updated and rerun at 23:24 CST. `cua-driver`
is then updated before its folder commit (2026-12-23 23:30:57 UTC) is 24 h old;
its normal eligibility is 12-25 07:30 CST. This is the owner's explicit
instruction for this package; the release-age rule itself is unchanged.
