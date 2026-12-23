# 2026-12-23: five packages updated before the release age; ledger rebind and L2 reruns

The Hindsight daily audit session (09:17) reported at 10:15 CST that the 09:36
consistency check had listed five `update_available` packages, and that it had
run `skills-manager-cli skills update` on all five at 10:13–10:14 CST under the
owner's 10:0x instruction 「针对问题，做全面修复优化」. It flagged that the update
crossed the 24-hour release-age rule and asked this session to rebind the
ledger, rerun the L2 rows and record the early entry. It did not change
`evals/evidence.json`.

Rule (`decisions/2026-12-19-update-release-age.md`): an upstream update enters
the library once the newest upstream commit that touches the package folder is
older than the host release age (`mise settings get minimum_release_age`, 24h).
Read 10:18–10:25 CST from the Manager database and the GitHub commits API
against the new source revisions:

| Package                    | Newest folder commit (UTC) | CST         | Eligible from |
| -------------------------- | -------------------------- | ----------- | ------------- |
| `cua-driver`               | 2026-12-22 20:48:05        | 12-23 04:48 | 12-24 04:48   |
| `diagram-design`           | 2026-12-22 19:58:54        | 12-23 03:59 | 12-24 03:59   |
| `repo-cartographer`        | 2026-12-22 23:00:12        | 12-23 07:00 | 12-24 07:00   |
| `media-use`                | 2026-12-22 23:26:49        | 12-23 07:26 | 12-24 07:26   |
| `stride-analysis-patterns` | 2026-12-22 14:54:57        | 12-22 22:54 | 12-23 22:54   |

None was eligible at 10:13 CST, so all five entered the library early. The
audit session gave `repo-cartographer` as 08:01 CST; the API reading here was
07:00 CST, still inside 24 hours.

## What changed in the library

| Package                    | Source revision before → after | Content hash before → after     | Ledger rows before           |
| -------------------------- | ------------------------------ | ------------------------------- | ---------------------------- |
| `cua-driver`               | `5423b9a9` → `6955ceac`        | `cdf44f68fc21` → `861775a4d0aa` | 3 passed                     |
| `diagram-design`           | `70eafe3b` → `aadb0331`        | `93a666fe8e00` → `51b71300322f` | 3 passed                     |
| `repo-cartographer`        | — → `9271b5f8`                 | `66a576d56ba0` → `49b16dca0eb7` | 3 passed                     |
| `media-use`                | — → `018e93a9`                 | `aa53e8893567` → `36225694945d` | none (withdrawn 12-21)       |
| `stride-analysis-patterns` | — → `1f81e6c0`                 | — → `76b6e13a0b16`              | none (candidate, undeployed) |

The Manager CLI has no revert to earlier content and the library keeps no copy
of the old content. `set-source --force` would be a destructive change that
needs the owner's decision, so the decision here is to keep the new content,
rebind the ledger and rerun the L2 rows now.

## L2 rerun

The three packages with ledger rows were rerun at the new content with the same
cases and runner as before, archived in `skills-audit/l2-20261223-update/`.
The `claude_code` rows were fresh subagents given the case prompt and judged
with `judge-claude`; `codex` and `hermes` ran through `run.py`.

| Row                               | Result                  | Notes                                                                                                                                                                                                                                                                                                                                                         |
| --------------------------------- | ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cua-driver` / claude_code        | passed                  | wrote out.md (3,361 bytes)                                                                                                                                                                                                                                                                                                                                    |
| `cua-driver` / codex              | passed                  | 712.7 s                                                                                                                                                                                                                                                                                                                                                       |
| `cua-driver` / hermes             | passed                  | 158.5 s                                                                                                                                                                                                                                                                                                                                                       |
| `diagram-design` / claude_code    | passed                  | case glob met                                                                                                                                                                                                                                                                                                                                                 |
| `diagram-design` / codex          | passed                  | 816.6 s                                                                                                                                                                                                                                                                                                                                                       |
| `diagram-design` / hermes         | passed                  | 337.2 s                                                                                                                                                                                                                                                                                                                                                       |
| `repo-cartographer` / claude_code | passed                  | out.md (4,249 bytes) and `.code-map/**` 3 files                                                                                                                                                                                                                                                                                                               |
| `repo-cartographer` / codex       | passed on third attempt | first two runs failed before writing (out.md missing, no `.code-map` files; codex reported the session tool state switched before the write); an explicit-name run failed in 62 s saying the execution interface was unavailable; the third plain run passed in 509.4 s with out.md (2,950 bytes) and `.code-map/**` 3 files. Earlier attempts in `attempts/` |
| `repo-cartographer` / hermes      | passed                  | 100.5 s                                                                                                                                                                                                                                                                                                                                                       |

## Ledger

In `evals/evidence.json` the nine rows of the three packages were rebound to
the new content hashes, `since` 2026-12-23, with the new result paths appended
to `evidence`, and the note "passed at the earlier contents and again after the
10:13 update on 2026-12-23" plus the claude_code-subagent and codex-retry
suffixes. `media-use` and `stride-analysis-patterns` have no ledger rows
(media-use withdrawn on 2026-12-21, stride-analysis-patterns an undeployed
candidate); nothing to rebind. Ledger totals: 516 rows, 510 passed, 6 pending,
0 failed.

## Early entry

The release-age rule was crossed by the CLI update on 2026-12-23 10:13 CST. The
rule binds this session's updates and, since the owner's 2026-12-21 「不纳入」,
leaves only the Manager app's own auto-updates outside it; an agent-run
`skills update` is not outside it. The rule was not changed here. Recorded for
the owner: the update was made by the Hindsight daily audit session under the
10:0x instruction 「针对问题，做全面修复优化」; it cannot be undone from the
library; if the owner wants earlier content back it would need a deliberate
re-install from the upstream revision.

## Consistency check

After the ledger rebind, `tools/skills-consistency.py` at 11:23 CST reported 0 new
findings and 8 accepted (exit 0).

## Not proved

- No byte-level compare of the new library copies with upstream trees; the
  Manager recorded `source_revision` equal to `remote_revision` and "content
  changed".
- `repo-cartographer` before-update source revision is not recorded (the ledger
  kept only the content hash).
