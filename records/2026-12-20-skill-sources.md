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

### What is still open on cli-anything

`codex-skill/SKILL.md` names `references/HARNESS.md`, `references/commands/`,
`references/guides/`, `references/docs/PREVIEW_PROTOCOL.md`, the three Python
scripts and `scripts/templates/`; the upstream Codex installer copies them
from `cli-anything-plugin/` and `docs/` when it installs, so the source
subpath alone does not carry them. The owner told the toolchain session to
complete the skill; it adds that same set from upstream `34f51953` to the
library directory. After that the library tree no longer hashes to the
recorded `e91ba900…`, and the three ledger rows must move to `pending` at
the new hash and pass L2 again. At 19:36 that work had not landed yet.

The `cli-anything` CLI binary is not on PATH at 19:20; the toolchain session
owns the CLI.

## Ledger and checks

- `evals/evidence.json` has 569 rows: the three `cli-anything` rows are the
  ones from 2026-12-19, `passed` at `e91ba900…`, which is the restored
  content again. The L2 run on the Owned package is not in the ledger.
- `tools/skills-consistency.json` is back to its 7 accepted entries.
- `tools/skills-consistency.py --no-updates` at 19:35: 0 new, 8 accepted.
  The 103 unit tests pass. `tools/intent.py --evaluate --check`: 206
  packages conform, 0 missing, unexpected or unmanaged pairs.

## Not proved

- That the completed library copy works on the three harnesses; the
  references are not in the library yet and no L2 run was made on them.
- That a later `skills update cli-anything` keeps files added to the library
  directory outside the source subpath; untested.
- That Codex lists the linked skill in its own catalog; `codex` has no
  skill-list command here.
- Where the `cli-anything` CLI binary comes from and whether it runs.
