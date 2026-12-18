# 2026-12-18: tool acceptance gate — Skills Manager v1.46.0

The stage 3 goal "工具过验收门" is the six hard requirements for the
executor in `skills-ideal-endstate-20261217.md` §7 (the shared notes folder):
a source pinned to a tag or commit; a hold the auto-updater cannot bypass;
state that can be exported, updates compared against the latest stable
release; CLI actions written to the audit log; no hidden writes. The tools
were read on 2026-12-18 CST: `skills-manager-cli --version` = 1.46.0, the
Manager database opened read-only, `set-source` / `update` / `export` help,
and the library backup repository.

## Skills Manager v1.46.0 against the six requirements

| # | Requirement | Evidence (read 2026-12-18 CST) | Verdict |
| - | ----------- | ------------------------------ | ------- |
| 1 | Source pinned to a tag or commit | `skills set-source --help` offers `--branch` only, so a tag name can be written and a commit cannot. 40 `[[pin]]` entries in `intent.toml`: 40 of 40 skills rows carry the tag as `source_branch` and its commit as `source_revision`, no `pin_drift` in the live consistency check. The single-package trial proved `skills check` and `skills update` respect the tag; an automatic round since the pins has not run (`auto_update_last_run_at` = `2026-12-17T13:18:15.525Z`, 21:18 CST, before the 23:4x CST pin batch). | Pass for tag; commit not offered; auto-round respect unproved |
| 2 | A hold the auto-updater cannot bypass | No hold column in the `skills` table and no hold command in the CLI; a hold is a tag pin. On 2026-12-17 11:45 the app's auto-updater updated 7 entries, two of them Hindsight copies held on 12-16 (notes `skills-audit/retro-20261217.md`); that hold existed only in session notes. With `auto_update_check_interval=off` the front-end still calls `checkAllSkillUpdates` on load (notes `skills-audit/phase0-20261217.md`). | Unproved for pins; the only observed hold was bypassed |
| 3 | State can be exported | `skills export --dest` exports one skill. The git backup repository holds 224 package trees and 224 `.skills-manager/skills/*.json` metadata files; it has no database file, so deployments (`skill_targets`), settings and `audit_log` are not exported. | Partial |
| 4 | Updates compared against the latest stable release | The Manager follows the upstream Git branch head: `source_branch` null means the default branch, `remote_revision` is the branch head commit. No release or stable channel exists in the CLI; the 12-17 retrospective records the same (「应用跟的是 Git 主干，不是最新稳定版」). | Fails |
| 5 | CLI actions written to the audit log | `audit_log` holds 4414 app-side `update` rows and its latest row is 6284 (`disable_agent` opencode, 12-18). The CLI `skills update hyperframes` on 12-18 and `set-source` / `update` in the 12-17 trial wrote no row. | Fails |
| 6 | No hidden writes | Writes not driven by the user's command were observed: `auto_update_last_run_at` written on app load; library file mtime changed at 17:20 and 17:28 with no `last_run` / `last_checked_at` movement (notes `skills-audit/phase0-20261217.md`); the app made its own backup commits and pushes at 11:47 and 11:51 on 12-17; list commands take the lock and touch the database. | Fails |

Verdict: Skills Manager v1.46.0 does not pass the gate. Requirements 4, 5
and 6 fail, 2 is unproved with a recorded bypass, 3 is partial, and 1 holds
for tags only. By the 12-17 ruling (「过不了硬要求才在副本、空库、限时按同判据试
Magpie；不并行两个库，不修厂商源码」) the time-boxed Magpie trial opens. This
record switches no executor: Skills Manager stays the executor while the
trial runs.

## Magpie 0.1.5560, isolated probe

Every command below ran with `HOME` set to a fresh temporary directory; the
real home was not touched and nothing was installed. The CLI is
`/Applications/magpie.app/Contents/MacOS/magpie` (`Info.plist`
`CFBundleShortVersionString` 0.1.5560).

- `magpie --help` exits 0 and lists a CLI for models, agents and a library:
  `magpie library [sync|instructions|mcp|skill]` manages shared instructions,
  MCP servers and skills written into the agents. `magpie backup` exports
  providers, keys, settings, profiles, agent models, the library and the
  usage history in one passphrase-sealed file (requirement 3 by design; not
  exercised). `magpie update channel stable|daily|every` and
  `magpie update auto on|off ...` exist for Magpie itself.
  `magpie library skill router on|off` gives each agent one `magpie-skills`
  skill that lists the library's (the router).
- Skills are installed from the app's Library page: the CLI has no
  install-from-source command and no branch, tag or commit argument for a
  skill. `magpie library skill update [name]` fetches a skill from GitHub
  again. Requirement 1 is not offered by the CLI.
- In the temporary `HOME`, `magpie status --json`, `settings list --json`
  and `library instructions` created `~/.config/magpie/` (`library.json`,
  `plugins.yml`, `gateway.json`, lock files); help output created nothing.
- One experiment: a fixture `probe-skill` under `$HOME/.agents/skills`, then
  `magpie library skill hand-over probe-skill`. It moved the folder to
  `~/.config/magpie/library/skills/probe-skill`, wrote `library.json` with
  `name`, `agents` (agy, antigravity, codex, grok, omp, opencode) and
  `home.dir` (an absolute path to the moved folder), and wrote the skill
  into those six agents' directories in the temporary HOME
  (`.codex/skills`, `.gemini/config/skills`, `.grok/skills`,
  `.omp/agent/skills`, `.config/opencode/skills`), creating directories for
  agents that were not present; `.claude/skills` was not written. The
  library record holds no source, revision or pin for a local skill. All
  writes stayed inside the temporary HOME.

## Not proved

- Magpie's GitHub-installed skills were not exercised: the CLI offers no
  install from source, so pin, hold and update behaviour of skills remains
  unmeasured; a trial of those needs the app's Library page.
- `magpie backup` and `magpie restore` were not run.
- The same six requirements remain unproven for Magpie; no executor switch
  is made.
