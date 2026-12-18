# 2026-12-18: Manager backup remote, backup settings and config

Read at 00:00–00:15 CST on 2026-12-18, with the app closed. Backup of the
Manager database before any write: `manager-db-20261218-before.sqlite` in the
shared skills-audit `backups/` folder.

## What was found

- The library backup repo (`~/Library/Application Support/skills-manager/library/skills`,
  branch `main`) had origin `https://github.com/HengYangDS/personal-agent-skills-library.git`,
  while the owner's other repos use ssh. `git ls-remote` over ssh works.
- The working tree had 33 pending changes: 32 `.skills-manager/skills/*.json`
  metadata files from pin batch 1 and `openmontage/SKILL.md` (path changed to
  the `current` symlink; not edited in this batch).
- The `git_backup_remote_url` setting was absent, so the Backup and Settings
  pages read an empty remote even though git origin was set.
- `custom_tools` held two entries, `jetbrains_codex` and `muse_code`; both
  were also in `disabled_tools`, their skill folders were empty, and no
  `skill_targets` row referenced them.

## What changed

1. `skills-manager-cli git set-remote git@github.com:HengYangDS/personal-agent-skills-library.git`
   set origin to ssh and kept `main` tracking `origin/main`.
2. The settings row `git_backup_remote_url` was written with the same ssh URL
   (plaintext; `SkillStore::get_setting` encrypts sensitive keys on first read,
   `skill_store.rs:644`).
3. Both dead custom tools were removed from `custom_tools` and
   `disabled_tools`; `agents list` went from 58 to 56, with four enabled:
   claude_code, codex, opencode, hermes.
4. `skills-manager-cli git commit` made `97f074b` and snapshot tag
   `sm-v-20261217-161532-97f074b`; `git push` pushed it over ssh.

## Verification

- `skills-manager-cli git status --json`: `remote_url` is the ssh URL,
  `has_changes` false, `ahead` 0, `behind` 0, `upstream_health` healthy.
- `git ls-remote` on the remote `refs/heads/main` equals local `HEAD`
  (`97f074b77e5892170c997b9650c0721f19e4cc33`).
- Consistency check (`--no-updates --json`) exits 0: new 0, accepted 8,
  unseen 0.

## Kept as is

`backup_auto_enabled` on; `backup_device_name` `yheng-macbook-pro`;
`git_backup_engine` absent (system git); `merge_engine` absent (object merge);
`auto_update_check_interval` off; no `auto_update_apply`; `close_action` hide
with the tray icon on by default; `theme` system; `language` absent, which
follows the system locale (zh-Hans-CN).

## Removed on the owner's approval (2026-12-18)

`~/.skills-manager/external/` holds eight `skills-*` state folders and one
stale symlink (`skills-f329e13aba` → a removed `library-0e7f75ac1f`), 640 MB
in all. Their databases show they were created for `/tmp/...` and worktree
skills roots during earlier rehearsals; no agent folder links into them.
`~/.skills-manager/skills-manager.db` is an empty legacy database (0 rows).

On 2026-12-18 the owner approved deleting both (「同意」「可删除」). Before the
delete: no link under `~/.claude/skills`, `~/.codex/skills`,
`~/.hermes/skills`, `~/.config/opencode/skills` or `~/.agents/skills` pointed
into `external/`; `lsof` showed no open handle and no Manager process ran; the
legacy database had 0 rows in `skills` and `skill_targets` (one row each in
`scenarios` and `active_scenario`). `~/.skills-manager/external` (640 MB,
8 `skills-*` folders and the stale `skills-f329e13aba` link) and the legacy
`skills-manager.db` with its `-shm` and `-wal` files were removed. Read back:
both paths no longer exist, `~/.skills-manager` holds `bin`, `cache`, `logs`,
`scenarios`, `skills` and `.secret.key`; `skills-manager-cli --json repo
status` still names the active library database, and `skills-consistency.py
--no-updates --json` exits 0 with new 0, accepted 8, unseen 0.

## Not proved

The app has not been reopened, so the next read of the plaintext
`git_backup_remote_url` (encrypt on read) and the next automatic backup push
over ssh have not been observed.
