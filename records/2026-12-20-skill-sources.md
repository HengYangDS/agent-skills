# rust-anything pinned to v6.3.0; cli-anything moved to the official channels (2026-12-20)

Two packages the toolchain session raised in the morning: `cli-anything`
was incomplete (its `SKILL.md` names references the installed copy did not
have), and `rust-anything` was "from another version" than CLI 6.3.0.
Both were first re-pointed in the Manager library. The owner then set the
principle that Skills should use their official sources where possible and
chose the official channels for `cli-anything`; `rust-anything` keeps its
official repository, pinned to the tag that matches the CLI.

## rust-anything: the skill that matches CLI 6.3.0

`/opt/homebrew/bin/rust-anything` is 6.3.0 (Homebrew, npm latest, published
2026-12-18) and carries no skill files on disk. `rust-anything setup
--agent claude --no-backup` with `HOME` pointed at a temporary directory
extracted the CLI's embedded skill: 14 files, `SKILL.md` 32,238 bytes,
identical byte for byte to the upstream tag `v6.3.0` (commit
`eb1940ff64a678511e25e2cc1d4f883b210fcd73`). The library held the `main`
head `f78a9d9f1268`; its skill names `rust-anything projects` and
`rust-anything equiv`, which CLI 6.3.0 rejects as unknown subcommands, and
`rust-anything doctor` reported the deployed Claude Code and Codex skills
as from another version.

The owner approved the source change. `skills-manager-cli skills set-source
rust-anything --branch v6.3.0 --force` finished at 18:53:04 (Manager row
`updated_at`):

| Field           | Before          | After           |
| --------------- | --------------- | --------------- |
| source_branch   | `main`          | `v6.3.0`        |
| source_revision | `f78a9d9f1268`  | `eb1940ff64a6`  |
| content_hash    | `a967a9c5166a…` | `ae7b8cd14900…` |
| update_status   | `up_to_date`    | `up_to_date`    |

The library holds the 14 files of tag `v6.3.0` and the three harness links
resolve to it. `rust-anything doctor` at 19:20 reports `ok Claude Code skill
~/.claude/skills/rust-anything/SKILL.md matches this version` and `ok Codex
skill ~/.codex/skills/rust-anything/SKILL.md matches this version`; it exits
1 for the Cursor, Gemini CLI and OpenCode entries, which this workstation
does not deploy.

### L2 rerun

A content change brings the three rows to `pending` at the new hash; the
same case and runner ran again. The runner is archived as
`skills-audit/l2-20261220-rust-anything-v630/`, copied from the run
directory at 19:19.

| Harness     | Started  | Ended    | Seconds | Outcome | Evidence                                     |
| ----------- | -------- | -------- | ------- | ------- | -------------------------------------------- |
| hermes      | 18:55:59 | 18:57:22 | 82.9    | passed  | `out.md` 1,953 bytes, skill loaded           |
| codex       | 18:57:31 | 18:58:44 | 72.6    | passed  | `out.md` 1,917 bytes, skill loaded           |
| claude_code | not kept | 19:00:04 | —       | passed  | `out.md` 1,843 bytes, `Skill(rust-anything)` |

The `claude_code` runner is a fresh subagent and its result file records no
start time. The three ledger rows are `passed` at `ae7b8cd1…`, `since`
2026-12-20, with the earlier evidence kept and the v6.3.0 result appended.

## cli-anything: Manager library to the official channels

Earlier in the afternoon the Manager row was re-pointed to the Owned
26-file package in `HengYangDS/personal-agent-skills` (content hash
`3fb131ca…`). An L2 run on that content passed on all three harnesses
(hermes 18:56:00–18:57:03, claude_code ended 19:00:34, codex
18:58:56–19:05:40). The owner rejected that source as soon as it was
reported. The library's previous entry came from upstream `codex-skill` at
`34f51953` (5 files, no references), which is what the toolchain session
reported incomplete.

The owner chose the official channels. The Manager undeployed
`cli-anything` from `claude_code`, `codex` and `hermes` at 19:13:22
(`audit_log` 6424–6426) and removed the entry at 19:14:33 (`audit_log`
6427); the library directory and the three links are gone. The upstream
repository `HKUDS/CLI-Anything` is at `34f519533bc175d2fe287ab8316b0dd99bb9cc43`
(2026-09-22, `main`; the latest release v0.4.0 is 48 commits behind).

| Harness     | Channel                           | Installed at | Location                                                         | Contents                                                                                |
| ----------- | --------------------------------- | ------------ | ---------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| claude_code | official plugin marketplace       | 19:15:57     | `~/.claude/plugins/cache/cli-anything/cli-anything/34f519533bc1` | plugin cache, 26 files; 5 skills (`cli-anything`, `list`, `refine`, `test`, `validate`) |
| codex       | `codex-skill/scripts/install.sh`  | 19:15:18     | `~/.codex/skills/cli-anything` (real folder)                     | 24 files                                                                                |
| hermes      | `hermes-skill/scripts/install.sh` | 19:15:18     | `~/.hermes/skills/cli-anything-hermes` (real folder)             | 4 files                                                                                 |

- Claude Code: `claude plugin marketplace add HKUDS/CLI-Anything --json`
  added the marketplace `cli-anything` at 19:14:53;
  `claude plugin install cli-anything@cli-anything --json` installed it at
  user scope, enabled, version `34f519533bc1`. `claude plugin details`
  lists Skills (5): `cli-anything`, `list`, `refine`, `test`, `validate`.
- Codex: a shallow clone of upstream was used to run the upstream
  installer. It wrote a real directory with `SKILL.md` (6,077 bytes,
  byte-identical to upstream), `references/HARNESS.md` (36,540 bytes), the
  five `references/commands/`, eight `references/guides/`,
  `references/docs/PREVIEW_PROTOCOL.md`, the three Python scripts and the
  template, as the upstream script's vendored set.
- Hermes: the upstream installer copied `hermes-skill/` to
  `~/.hermes/skills/cli-anything-hermes`: `SKILL.md` (4,562 bytes,
  byte-identical to upstream), `agents/hermes.yaml`, `scripts/install.sh`
  and `scripts/install.ps1`. `hermes skills list` shows
  `cli-anything-hermes` as a local, enabled skill. The Hermes skill does
  not vendor the methodology; it tells the agent to clone
  `cli-anything-plugin` from GitHub when no local copy is present.

The `cli-anything` CLI binary is not on PATH at 19:20; the toolchain session
owns the CLI.

## Ledger and checks

- `evals/evidence.json`: 569 rows became 566. The three `cli-anything` rows
  were removed, because the package is no longer in the library and a kept
  row would be reported as `evidence_expired`. The success of the L2 run on
  the Owned package was not archived: the package left the library with the
  owner's decision.
- `tools/skills-consistency.json` accepts two new findings,
  `unmanaged:codex:cli-anything` and `unmanaged:hermes:cli-anything-hermes`:
  each is the folder the publisher's own installer wrote, and Codex and
  Hermes have no plugin channel for this publisher.
- `tools/skills-consistency.py --no-updates` at 19:19: 0 new, 10 accepted.
  The 103 unit tests pass. `tools/intent.py --evaluate --check`: 205
  packages conform, 0 missing, unexpected or unmanaged pairs.

## Not proved

- That a fresh Claude Code session loads the five plugin skills; only the
  plugin cache, `claude plugin list` and `claude plugin details` were read.
- That Codex lists the installed skill in its own catalog; `codex` has no
  skill-list command here, and the evidence is the real folder at the
  native root with files identical to upstream.
- That a Hermes task with the official skill can fetch the methodology
  from GitHub; no L2 run was made on the official channels.
- Where the `cli-anything` CLI binary comes from and whether it runs.
