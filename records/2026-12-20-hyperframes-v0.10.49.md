# HyperFrames skills pinned to tag v0.10.49 (2026-12-20)

The owner asked to align the version of `hyperframes-cli`. The installed
CLI is npm global `hyperframes@0.10.49` (`hyperframes --version` printed
0.10.49 at 21:46 CST). The library's `hyperframes-cli` and `hyperframes`
came from upstream `main` and held the same skill files as tag `v0.10.56`,
which is newer than the installed CLI. `hyperframes skills check --json`
reported both as `outdated` against its bundled ref `v0.10.49`. Latest
release v0.10.56 was tagged 2026-12-20 14:39 CST, inside this session's
24-hour release-age wait (`decisions/2026-12-19-update-release-age.md`),
and the CLI itself is host software this session does not upgrade. Both
packages were therefore pinned to `v0.10.49` (commit
`cbd684ee73f2d182aa18659bffe5d449bb2e3b33`, released 2026-12-18), the
same commit as the installed CLI tag.

## Source change

`skills set-source <name> --git-url https://github.com/heygen-com/hyperframes.git --branch v0.10.49 --force --json`
ran for `hyperframes-cli` at 21:30:55 and `hyperframes` at 21:31:01
(times from the Manager's `last_checked_at`).

| Package           | Branch     | `source_revision`                          | Content hash   | Update status |
| ----------------- | ---------- | ------------------------------------------ | -------------- | ------------- |
| `hyperframes-cli` | `v0.10.49` | `cbd684ee73f2d182aa18659bffe5d449bb2e3b33` | `8d24abc28739` | `up_to_date`  |
| `hyperframes`     | `v0.10.49` | `cbd684ee73f2d182aa18659bffe5d449bb2e3b33` | `411984edfa25` | `up_to_date`  |

The content hashes before the pin were `76fb5a175ba2…` (`hyperframes-cli`)
and `2ec649e20cfc…` (`hyperframes`, upstream `main`). The CLI's own skill
bundle hash gives the same picture: the pinned copies hash
`94332b5aaea4ea33` (`hyperframes-cli`, equal to the CLI's bundled copy and
its `latestHash`) and `5f58dcb0697df48b` (`hyperframes`); the earlier
`hyperframes` copy hashed `744ee7dc58bc32ad`, equal to tag `v0.10.56`.
Between v0.10.49 and v0.10.56 four skill files changed (28 insertions,
8 deletions): `hyperframes-cli/references/preview-render.md`,
`hyperframes/SKILL.md`, `hyperframes/references/format.md` and
`hyperframes/references/review.md`.

After the pin both library folders were `diff -rq` identical to the tag
`v0.10.49` tree, and all six harness links (`~/.claude/skills`,
`~/.codex/skills`, `~/.hermes/skills` × both names) resolve to the
library folders. `hyperframes skills check --json` then reported ref
`v0.10.49`, `current 9, outdated 0, missing 1 (agent-wrapped, community),
coreMissing 0`.

## Ledger

Under STANDARD.md sync rule 5 the six ledger rows for `hyperframes` and
`hyperframes-cli` on `claude_code`, `codex` and `hermes` moved to the new
content hashes, `pending` from 2026-12-20 with `due` 2026-12-26, keeping
their earlier evidence. They ran again from 21:34 to 21:44 with the same
cases and runner as before:

| Row                                 | Result                   | Time                       | Output checked                                     |
| ----------------------------------- | ------------------------ | -------------------------- | -------------------------------------------------- |
| `hyperframes-cli` / claude_code     | passed, skill loaded     | ended 21:37:11             | `out.md` 1,323 bytes; 7 files under `q4-card/`     |
| `hyperframes-cli` / codex           | passed, skill loaded     | 297.9 s, 21:34:25–21:39:23 | `out.md` 2,865 bytes; 7 files under `q4-card/`     |
| `hyperframes-cli` / hermes          | passed, skill loaded     | 86.0 s, 21:34:23–21:35:49  | `out.md` 1,446 bytes; 7 files under `q4-card/`     |
| `hyperframes` / claude_code         | passed, skill loaded     | ended 21:42:43             | `out.md` 2,524 bytes; one HTML file                |
| `hyperframes` / codex               | passed, skill loaded     | 286.2 s, 21:39:23–21:44:09 | `out.md` 964 bytes; 2 HTML files                   |
| `hyperframes` / hermes              | failed, skill not loaded | 119.4 s, 21:35:49–21:37:49 | `out.md` 1,923 bytes; the task itself was accepted |
| `hyperframes` / hermes, skill named | passed, skill loaded     | 356.9 s, 21:38:11–21:44:08 | `out.md` 1,900 bytes; 2 HTML files                 |

The plain Hermes request again did not select the skill, as on both
earlier contents; the task passed when the skill was named. All six rows
are `passed` with notes recording the earlier passes and this one; the
`hyperframes` / hermes row cites both new result files. The results,
logs, work folders, runner, cases and Claude Code transcript map are in
`skills-audit/l2-20261220-hyperframes-v01049/`.

## Not proved

- The Skills Manager app applies its own updates without the 24-hour wait
  (it did so at 17:00), so it could move the library back to upstream
  `main` on its own. From 2026-12-21 14:39 CST this session may move both
  packages to v0.10.56 under the release-age rule; aligning them with the
  CLI again would then wait for the CLI owner to upgrade `hyperframes`.
- The CLI `skills check` covers the nine skills installed through
  HyperFrames; other harnesses are not checked by it.
