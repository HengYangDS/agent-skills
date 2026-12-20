# Hermes Agent local install: runtime Python and residue of the last update

Read-only check, 2026-12-19 12:00–12:25 (+0800). Method: the local maintenance notes
(`hermes-local-maintenance` skill, `references/local-maintenance.md` §1–4). Nothing was updated,
deleted, repaired or reconfigured. Hermes' own read commands (`hermes --version`, `hermes doctor`,
`hermes pm doctor`, `hermes update --check`) write their own logs and runtime lease files as they
always do; the checkout's `FETCH_HEAD` was unchanged afterwards (still 2026-12-19 04:51).

## Summary

- **Runtime Python**: PM-managed CPython 3.14.9 at
  `~/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3.14`, started with `-I`, loading
  packages from the selected PM venv
  `~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv`
  (built 2026-12-19 11:16). Not Homebrew Python, and no repo-local `venv/` or `.venv/` exists.
- **Last update**: `hermes update --yes`, 2026-12-18 07:15:01–07:16:23, v1.0.3 (0d114645) →
  v1.0.6 (bfc3c81c), receipt outcome `success`, exit 0. Checkout clean and detached at the release.
- **Left behind by it**, in order of importance:
  1. Its pre-update state snapshot does not exist. The update reported
     `20261217-231502-pre-update`, but `~/.hermes/state-snapshots/` holds only a hand-named
     `codex-pre-v0.23.3-20261120`, which sorts ahead of every timestamped name, so the keep-1 prune
     deletes each new pre-update snapshot as soon as it is written. The same happened to all four
     December updates. This update has no state recovery point.
  2. Three superseded dependency generations of the CLI install (about 1.35 GB by `du`) that no
     process holds and that are older than the collector's 24-hour floor, but were not collected.
- Nothing else from this update is stuck: no live update marker, no held checkout lock, no
  interrupted pull, no partial downloads, no update tag or stash.
- `hermes update --check`: stable **v1.0.7** (364f6582025d) is available. The Desktop app bundle
  is already 1.0.7, while the CLI checkout is v1.0.6.

## 1. Which Python Hermes really runs

| Layer            | Finding                                                                                                                                              | Evidence                                                                                                                                                                                                                                                                                                                                  |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Shim             | `~/.local/bin/hermes` execs `~/.hermes/hermes-agent/.hermes/bin/hermes`                                                                              | `cat ~/.local/bin/hermes`                                                                                                                                                                                                                                                                                                                 |
| Launcher         | execs `~/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -c …`, inserts the checkout on `sys.path`, imports `hermes_bootstrap`      | `~/.hermes/hermes-agent/.hermes/bin/hermes --print-runtime-command`                                                                                                                                                                                                                                                                       |
| Interpreter      | CPython 3.14.9, the binary `python3.14` in that tools directory                                                                                      | `lsof -p 34075` (txt entry); `hermes --version`                                                                                                                                                                                                                                                                                           |
| Packages         | `installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv` (`pyvenv.cfg` home = the same tools Python, `hermes-pm-built = true`) | gateway PID 34075 maps its `.so` files from that `site-packages`; its env has `PYTHONPATH=<checkout>:<that site-packages>` (`ps eww -p 34075`); PM's `selected_venv()` returns it; `hermes doctor` prints "Runtime venv staged (…3bdfca9e…/venv) (active in this process)"; `import hermes_bootstrap, pydantic` resolves pydantic from it |
| Install id       | the checkout `~/.hermes/hermes-agent` maps to install `8c84f5f1cf781a76`                                                                             | `pm.environments.install_key()`                                                                                                                                                                                                                                                                                                           |
| Repo-local venvs | neither `~/.hermes/hermes-agent/venv` nor `.venv` exists; `base_venv()` names `venv/` only as the pre-first-sync fallback                            | `ls -lad`                                                                                                                                                                                                                                                                                                                                 |

Every process holding a lease on a CLI dependency generation holds the selected one only (six
processes at the first reading, five at the second, gateway 34075 in both).

The Homebrew Python processes `worker.py hermes N 4` (`/opt/homebrew/Cellar/python@3.14/3.14.11`)
are an outside harness that launches `hermes` through the shim; Hermes itself still runs the tools
Python.

Dependency compatibility (`uv pip check` with the runtime python): 108 packages, one reported
incompatibility, `browser-harness 0.1.13` requires `pillow==12.3.0` but `13.0.0` is installed.
This is a deliberate upstream override: `pyproject.toml` lines 690–700 hold Pillow at 13.0.0 for the
13.0.0 security advisories and say PM's own `uv pip check` accepts this mismatch. It is not a
defect, and per notes §1.5 nothing should be pip-installed into the runtime env. A health-check
baseline should accept this line with that reason.

## 2. What the last update left behind

Update facts (`~/.hermes/logs/update_receipts/latest-update.json`, `~/.hermes/logs/update.log`):
PID 74761; stages plan, snapshot, apply, deps, build all `success`; restart `skipped` ("every
running gateway already serves the checkout code"); `pm_sync_outcome: ok`. Mode
`updates.pre_update_backup` = `quick` (`hermes config get updates.pre_update_backup`), so no zip
was made.

### 2.1 Finding: the pre-update snapshot is deleted on creation (action for the owner)

- The update printed `◆ Pre-update snapshot: 20261217-231502-pre-update` and the receipt records
  `pre_update_backup ok, snapshot=20261217-231502-pre-update`.
- `~/.hermes/state-snapshots/` now holds only `codex-pre-v0.23.3-20261120/` (a lone `state.db`,
  69 MB, 2026-11-20, no `manifest.json`); the directory's mtime is 2026-12-18 07:15:03, the moment of
  that snapshot.
- Mechanism (code read in the installed checkout): `hermes_cli/update_cmd_maint.py:32`
  `_PRE_UPDATE_SNAPSHOT_KEEP = 1`; after publishing, `backup.py:1354` calls
  `_prune_quick_snapshots(root, keep=1)`, which (`backup.py:1859–1882`) sorts every non-hidden
  directory by **name**, newest first, and removes all but the first. Sorted that way,
  `codex-pre-v0.23.3-20261120` comes before `20261217-231502-pre-update` (`c` sorts after digits),
  so the snapshot just written is the one removed.
- `update.log` shows the same for every update since that directory appeared: 2026-12-07
  (`20261207-140214-pre-update`), 2026-12-09, 2026-12-13 and 2026-12-18. None of them is on disk.
- Consequence: the update's automatic state.db restore (`_restore_state_db_from_snapshot`) and a
  manual `/backup snapshot restore` have nothing to restore for this update. The newest surviving
  recovery point is the full zip `~/.hermes/backups/pre-update-2026-12-13-194922.zip` (1.3 GB),
  taken before v1.0.0 → v1.0.3.
- Judgement: almost certain, from code plus disk state; the prune was not observed live.
- Fix belongs to the owner (not done): move `codex-pre-v0.23.3-20261120/` out of
  `state-snapshots/` (for example under `~/.hermes/backups/`), or retire it if v0.23.3 no longer
  needs a rollback point (notes §4: keep a pre-cutover snapshot only until that version is verified
  stable; the checkout is now v1.0.6). The prune counting a directory without `manifest.json` and
  ordering by name is a probable upstream defect worth reporting.

### 2.2 Finding: superseded dependency generations not yet collected

Install `8c84f5f1cf781a76` (the CLI checkout). Ages are at 12:2x on 2026-12-19, taken from
`.lease-managed` mtime; holders are from `lsof +D <install>/leases/environments/<id>`.

| Generation  | Created     | Origin                              | Size (`du`) | Lease holders | Collectable now? |
| ----------- | ----------- | ----------------------------------- | ----------- | ------------- | ---------------- |
| `3bdfca9e…` | 12-19 11:16 | selected                            | 450 MB      | 5 processes   | no (selected)    |
| `f11a9955…` | 12-17 20:03 | the generation this update replaced | 448 MB      | none          | yes (40 h)       |
| `97ca69bc…` | 12-18 07:15 | built by this update                | 450 MB      | none          | yes (29 h)       |
| `2ee20739…` | 12-18 09:18 | sync after the update               | 450 MB      | none          | yes (27 h)       |
| `46b903c4…` | 12-19 11:15 | today's syncs                       | 450 MB      | none          | from 12-20 11:15 |
| `a3e074c3…` | 12-19 11:16 | today's syncs                       | 450 MB      | none          | from 12-20 11:16 |

- The collector's own rules (`hermes_cli/runtime_state.py:264` `collect_generations`): remove an
  unselected, lease-managed generation with no held lease whose marker is ≥ 86 400 s old. Every
  successful sync calls it (`hermes_cli/venv_sync.py:135`), and so does `hermes pm gc`.
- The 11:15–11:16 syncs today should have collected the first three but did not; no collector line
  was found in `agent.log`, `errors.log` or `gateway.log`. A likely reason is that a process alive
  then (the gateway restarted at 11:15:05 and again at 11:55:17) still pinned them, but this is
  unproven.
- No action needed for correctness. They go at the next successful sync, or with
  `hermes pm gc`. That command has no dry-run (`hermes pm gc --help` shows only `-h`) and also
  removes unreferenced store entries, so it was not run.
- `du` counts APFS clones and hardlinks once per directory; the space actually freed is unproven.

### 2.3 Checked and clean (no action)

| Item                                                 | State                                                                                                                                                                                                                                                                                         | Command                                                          |
| ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Update marker `~/.hermes/.hermes-update-in-progress` | absent; only its 0-byte mutex `.lock` (2026-10-09), unheld                                                                                                                                                                                                                                    | `ls -la ~/.hermes`; `lsof <file>`                                |
| Checkout lock `.git/hermes-update.lock`              | file remains with PID 74761 (dead), no holder; it is a flock file and a file nobody locks reads as free (`update_lock.py:1453`)                                                                                                                                                               | `cat`; `ps -p 74761`; `lsof`                                     |
| `.git/hermes-commit-graph.lock`                      | PID 93741 (dead), flock file never unlinked by design (`git_commit_graph.py`)                                                                                                                                                                                                                 | `cat`; `lsof`                                                    |
| Interrupted pull                                     | `.git/hermes-update-pull` absent; `.git/hermes-update-recovery/0d1146…/` is the single closure kept by design (`update_cmd_commit.py:318`, whose loop at line 366 drops older ones) and stays dormant without the pull record                                                                 | `ls -la .git`                                                    |
| Checkout                                             | `git status --porcelain` empty; HEAD bfc3c81 and the pre-update HEAD 0d114645 are both on `origin/main`; no `pre-update-*` tags, no stash, one worktree                                                                                                                                       | `git status`, `merge-base --is-ancestor`, `tag -l`, `stash list` |
| Earlier local fixes (not this update)                | `e7803cef`, `fd640add` (2026-11-28) and `f4664fce` (2026-11-21) are not upstream (`git cherry` marks `+`) and on no branch, but are reachable from the update's own backup refs `refs/hermes-update-backups/detached-main-20261207-140241-e7803cef6d71` and `…-20261124-092044-f4664fcea64b`  | `git cherry -v`, `for-each-ref`, `merge-base --is-ancestor`      |
| Partial downloads `~/.hermes/cache/partials/`        | 0 `.part`/`.ranges` files, 26 empty lock files, 0 B                                                                                                                                                                                                                                           | `find`, `du`                                                     |
| `hermes doctor`                                      | no "stale channel record" line this run; its warnings are the expected keyless ones (missing API keys/OAuth, optional messaging packages, toolsets with unmet deps; notes §3), plus `cache/pnpm` 1.4 GB and `cache/uv` 1.2 GB "outside every pruner"; exit 1 for "configure missing API keys" | `NO_COLOR=1 TERM=dumb hermes doctor` (27 s)                      |
| `hermes pm doctor`                                   | all pinned tools present; `llamacpp-metal: outdated`; uv cache has no corrupt entries                                                                                                                                                                                                         | `hermes pm doctor` (4 s)                                         |
| PM sync receipt                                      | latest sync 2026-12-19 03:16:40Z `outcome: ok`, no warnings                                                                                                                                                                                                                                   | `hermes pm status`                                               |
| `.restart_pending.json`                              | from a gateway restart at 2026-12-18 22:02, not from the update; kept because no home channel received the notice (`delivered_targets: []`)                                                                                                                                                   | `cat`; `gateway/restart_notice.py`                               |

## 3. Not from the last update (recorded so it is not mistaken for update residue)

- Desktop app install `755d18fbe26cd996` (= `/Applications/Hermes Agent.app/…/agent-payload/hermes-agent`,
  computed with `install_key`): five generations of about 1.2 GB each from 2026-12-17, four
  unselected, none held; the app is not running. Its own PM reclaims them on its next sync.
- Install `188dc7f6c7f5e2ac` (about 820 MB, 2026-11-16) belongs to the Codex worktree
  `~/.codex/worktrees/hermes-main-e962-followthrough/hermes-agent`, which still exists.
  `bc53c5fb6c0a4b47` holds only a 2.4 MB PM runtime (2026-10-27), owner not identified.
- Two foreign gateways from aigw verification have run since 2026-12-07 (PIDs 91216 and 91595,
  about 84 MB RSS each, temporary homes under `$TMPDIR/aigw-hermes-verify-*`). The update left them
  alone by design. Their owner is the aigw verification work, not this install.
- `~/.hermes/tools/chromium-1248` (367 MB) is not referenced by `tools/facts.json`, `config.yaml`,
  LaunchAgents or `~/.local/bin`, and nothing holds it; it predates this update (current entry
  `chromium-1254`, 2026-12-07). `cua-driver-0.21.0` is PM's recorded `previous` version, kept on
  purpose.

## 4. Unproven

- Why today's syncs did not collect `f11a9955`, `97ca69bc` and `2ee20739` (§2.2).
- How much disk the superseded generations really occupy once shared clones are counted.
- That the snapshot was removed by the prune rather than by something else at 07:15:03. Code and
  timing make it almost certain, but no log line records the prune.

## 5. Next steps (owner's decision; none were run)

1. Before the next `hermes update`, move `~/.hermes/state-snapshots/codex-pre-v0.23.3-20261120/`
   out of `state-snapshots/`, so the pre-update snapshot survives. Check afterwards that
   `ls ~/.hermes/state-snapshots/` shows the new `*-pre-update` directory.
2. Optionally reclaim the superseded generations with `hermes pm gc` (it deletes and has no dry
   run), or leave them for the next successful sync.
3. v1.0.7 is available; update when wanted, after step 1.

## Commands run (all read-only)

```sh
cat ~/.local/bin/hermes
head -200 ~/.hermes/hermes-agent/.hermes/bin/hermes
~/.hermes/hermes-agent/.hermes/bin/hermes --print-runtime-command
ps -axww -o pid,ppid,lstart,command | grep -i hermes
lsof -p 34075 | grep -E 'site-packages|installs/'
ps eww -p 34075 | tr ' ' '\n' | grep -E '^(PYTHONPATH|HERMES_HOME)='
cat ~/.hermes/installs/*/facts.json
cat ~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/pyvenv.cfg
~/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -B -c \
  'import sys; sys.path.insert(0,"/Users/yheng/.hermes/hermes-agent"); from pathlib import Path; \
   from pm.environments import selected_venv, base_venv; r=Path("/Users/yheng/.hermes/hermes-agent"); \
   print(selected_venv(r), base_venv(r))'
~/.hermes/tools/uv-0.13.5-darwin-arm64/uv pip check \
  --python ~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/bin/python
hermes --version
hermes update --check
NO_COLOR=1 TERM=dumb hermes doctor            # saved, ANSI stripped, as doctor.txt
hermes pm doctor
hermes pm status
hermes config get updates.pre_update_backup
cat ~/.hermes/logs/update_receipts/latest-update.json
grep -n "=== hermes update started 2026-12\|Pre-update snapshot" ~/.hermes/logs/update.log
ls -la ~/.hermes/state-snapshots ~/.hermes/backups
git -C ~/.hermes/hermes-agent --no-optional-locks status --porcelain
git -C ~/.hermes/hermes-agent --no-optional-locks reflog -n 12 --date=iso
git -C ~/.hermes/hermes-agent --no-optional-locks cherry -v origin/main e7803cef6d a428f5344f
git -C ~/.hermes/hermes-agent --no-optional-locks for-each-ref --format='%(refname)' refs/
git -C ~/.hermes/hermes-agent --no-optional-locks merge-base --is-ancestor <commit> <ref>
cat ~/.hermes/hermes-agent/.git/hermes-update.lock ~/.hermes/hermes-agent/.git/hermes-commit-graph.lock
lsof ~/.hermes/.hermes-update-in-progress.lock ~/.hermes/hermes-agent/.git/hermes-update.lock
stat -f %m <install>/environments/<id>/.lease-managed
lsof +D <install>/leases/environments/<id>
du -sh ~/.hermes/installs/*/environments/* ~/.hermes/cache/*
find ~/.hermes/cache/partials -maxdepth 2
```
