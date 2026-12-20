# rust-anything pinned to v6.3.0; cli-anything back in the library from the official repository (2026-12-20)

Two packages the toolchain session raised in the morning: `cli-anything`
was incomplete (its `SKILL.md` names references the installed copy did not
have), and `rust-anything` was "from another version" than CLI 6.3.0.

The owner set the principle that Skills should use their official sources
where possible, and then stated what that means here: the official source
is the official git repository, held once in the Manager library and mapped
to each agent by deployment. `rust-anything` keeps its official repository,
pinned to the tag that matches the CLI. `cli-anything` was briefly installed
per agent through each harness's own channel; the owner rejected that, the
installs were undone, and the Manager entry was restored from the official
repository.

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

## cli-anything: back to one library source

Earlier in the afternoon the Manager row was re-pointed to the Owned
26-file package in `HengYangDS/personal-agent-skills` (content hash
`3fb131ca…`). An L2 run on that content passed on all three harnesses
(hermes 18:56:00–18:57:03, claude_code ended 19:00:34, codex
18:58:56–19:05:40). The owner rejected that source when it was reported.
The library entry before that re-point came from upstream `codex-skill` at
`34f51953` (5 files, no references), which is the gap the toolchain session
had raised.

### The per-agent detour and its reversal

The owner first chose an option I worded as "official channels": the
Claude Code plugin marketplace and the upstream Codex and Hermes installers.
At 19:13:22 the Manager undeployed `cli-anything` from `claude_code`,
`codex` and `hermes` (`audit_log` 6424–6426) and at 19:14:33 removed the
entry (`audit_log` 6427). Then:

| Harness     | What was installed                                                                                 | At                |
| ----------- | -------------------------------------------------------------------------------------------------- | ----------------- |
| claude_code | marketplace `cli-anything` from `HKUDS/CLI-Anything`; plugin `cli-anything@cli-anything`, 5 skills | 19:14:53–19:15:57 |
| codex       | `~/.codex/skills/cli-anything`, 24 files written by `codex-skill/scripts/install.sh`               | 19:15:18          |
| hermes      | `~/.hermes/skills/cli-anything-hermes`, 4 files written by `hermes-skill/scripts/install.sh`       | 19:15:18          |

The owner then wrote that "official" means the official git repository and
asked why each agent had its own install. The three installs were undone
around 19:30: `claude plugin uninstall cli-anything@cli-anything` and
`claude plugin marketplace remove cli-anything` (its cache directory
removed too), and the two installer-written folders deleted. At 19:33
`skills-manager-cli skills install https://github.com/HKUDS/CLI-Anything/tree/main/codex-skill`
created one library entry again:

| Field           | Value                                                         |
| --------------- | ------------------------------------------------------------- |
| id              | `d8364155-1e9c-4234-8141-7aa696c9a35d`                        |
| source_ref      | `https://github.com/HKUDS/CLI-Anything/tree/main/codex-skill` |
| source_subpath  | `codex-skill`                                                 |
| source_branch   | `main`                                                        |
| source_revision | `34f519533bc1`                                                |
| content_hash    | `e91ba900ada5…`                                               |

The library holds the 5 files of upstream `codex-skill`: `SKILL.md`,
`agents/openai.yaml`, `scripts/install.sh`, `scripts/install.ps1` and
`tests/test_install.sh`. Deploy was dry-run and then applied to
`claude_code`, `codex` and `hermes`; the three links resolve to the library,
`hermes skills list` shows `cli-anything` as a local, enabled skill, and the
Claude Code session lists `cli-anything` among its available Skills.

### The references the subpath lacks

`codex-skill/SKILL.md` names `references/HARNESS.md`, `references/commands/`,
`references/guides/`, `references/docs/PREVIEW_PROTOCOL.md`, the three Python
scripts and `scripts/templates/`; the upstream Codex installer copies them
from `cli-anything-plugin/` and `docs/` when it installs, so the source
subpath alone does not carry them. The owner told the toolchain session to
complete the skill; at 19:37:16–19:37:20 it added those 19 files to the
library directory and left the five original files unchanged. Every one of
the 24 files is byte-identical, executable bit included, to its upstream
source at `34f519533bc1` (compared in a fresh clone at 19:41). The library
tree's content hash is now `e0833381fc22…`, and the Manager row records that
hash.

The `cli-anything` CLI binary is not on PATH at 19:20; the toolchain session
owns the CLI.

### L2 rerun on the completed content

The three ledger rows moved to `pending` at `e0833381…` on 2026-12-20 and the
same case and runner ran again. The runner is archived as
`skills-audit/l2-20261220-cli-anything-complete/`.

| Harness     | Started  | Ended    | Seconds | Outcome | Evidence                                                                                                              |
| ----------- | -------- | -------- | ------- | ------- | --------------------------------------------------------------------------------------------------------------------- |
| hermes      | 19:44:47 | 19:46:18 | 90.4    | passed  | `skill_view` listed `references/HARNESS.md`; `out.md` 4,802 bytes, `harness/commands.json` 2,550 bytes                |
| codex       | 19:44:49 | 19:49:55 | 306.4   | passed  | read `~/.codex/skills/cli-anything/SKILL.md` and `references/HARNESS.md`; `out.md` 5,033 bytes, `commands.json` 2,638 |
| claude_code | not kept | 19:52:49 | —       | passed  | `Skill(cli-anything)`; `Read` of `references/HARNESS.md`; `out.md` 17,405 bytes, `commands.json` 33,440 bytes         |

All three reached the references through the Manager links. The rows are
`passed` at `e0833381…`, `since` 2026-12-20, with the 2026-12-19 evidence
kept and the new result appended.

### What `skills update` does with the added files

Tested on an isolated copy at 20:57–21:00, with the real library and
database untouched: the library (without `cache/`) was copied into a temporary
`HOME`, the copy's `source_revision` was set to the parent commit
`9aa2cfc87af4…` so an update was pending, and `skills update cli-anything
--json` ran twice under `HOME=<copy>`. Both runs returned
`update_status: update_available`, `refreshed: false`, `error: null` and
`held_back_removals: ["library: references/", "library: scripts/preview_bundle.py",
"library: scripts/repl_skin.py", "library: scripts/skill_generator.py",
"library: scripts/templates/"]`. All 24 files stayed in place with unchanged
mtimes (`SKILL.md` 19:33:28, `references/HARNESS.md` 19:37:16); the copy's
`source_revision` moved to `34f51953…`, its `content_hash` stayed
`e0833381…`, and its `update_status` stayed `update_available`. So the Manager
holds back the removals and does not refresh, rather than deleting the 19
files; it also does not apply changes to the 5 source files while they exist.
In the real library `source_revision` is `34f51953…`, the current tip of
upstream `main` (`skills check` reports `up_to_date`), so nothing is pending
today.

## Ledger and checks

- `evals/evidence.json` has 569 rows: the three `cli-anything` rows are
  `passed` at `e0833381…` with two evidence paths each. The L2 run on the
  Owned package is not in the ledger.
- `tools/skills-consistency.json` is back to its 7 accepted entries.
- `tools/skills-consistency.py --no-updates` at 19:53: 0 new, 8 accepted.
  The 103 unit tests pass. `tools/intent.py --evaluate --check`: 206
  packages conform, 0 missing, unexpected or unmanaged pairs.

## Not proved

- Whether a held-back update can be resolved once upstream changes the
  subpath (by removing the 19 added files and updating again, or otherwise);
  not tested and not needed while upstream `main` stays at `34f51953…`.
- That Codex lists the linked skill in its own catalog; `codex` has no
  skill-list command here.
- Where the `cli-anything` CLI binary comes from and whether it runs.
