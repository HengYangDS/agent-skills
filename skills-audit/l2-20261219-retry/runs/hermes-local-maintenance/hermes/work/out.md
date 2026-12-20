# Hermes Agent local install check (read-only) — 2026-12-19

All checks were read-only. Nothing was updated, deleted or moved.

## 1. Which Python Hermes really runs

Answer: CPython 3.14.9 from `~/.hermes/tools/python-3.14.9+20261021-darwin-arm64`, with site-packages loaded from the
PM-managed venv `~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv`
(`Python 3.14.9`, venv interpreter symlinked to the tools python).

Launcher chain:

1. `~/.local/bin/hermes` (sh shim) execs `~/.hermes/hermes-agent/.hermes/bin/hermes`.
2. That launcher execs `~/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -c '...'`, which puts
   `~/.hermes/hermes-agent` on `sys.path` and runs `hermes_cli.main`.
3. Dependency selection comes from PM: `pm.environments.selected_venv()` reads the record in
   `~/.hermes/installs/8c84f5f1cf781a76/facts.json` → `3bdfca9eaa4549d5b62267aeea606559/venv`.

Verified against the live processes (both map `site-packages` into that venv):

- PID 19791 — the `hermes -z` process answering this request (parent of PID 19791 is the run harness).
- PID 48849 — `python3 -m hermes_cli.main --profile default gateway run ...` (supervised by osascript from the
  `ai.hermes.gateway` launchd job).

Compatibility check: `uv pip check --python <venv>/bin/python` → 108 packages, **1 incompatibility**:
`browser-harness` requires `pillow==12.3.0`, but `13.0.0` is installed (exit code 1).

Commands used:

```sh
cat ~/.local/bin/hermes
ls -la ~/.hermes/hermes-agent/.hermes/bin/
~/.local/bin/hermes --print-runtime-command
ps -axo pid,ppid,lstart,command | grep -i hermes | grep -v grep
lsof -p 19791  | grep -i site-packages | awk '{print $NF}' | sort -u
lsof -p 48849  | grep -i site-packages | awk '{print $NF}' | sort -u
PYTHONDONTWRITEBYTECODE=1 ~/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -c \
  "import sys; sys.path.insert(0,'/Users/yheng/.hermes/hermes-agent'); \
   from pm.environments import selected_venv; print(selected_venv('/Users/yheng/.hermes/hermes-agent'))"
cat ~/.hermes/installs/8c84f5f1cf781a76/facts.json
cat ~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/pyvenv.cfg
uv pip check --python ~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/bin/python
```

## 2. The last update

From `~/.hermes/logs/update.log` and `~/.hermes/logs/update_receipts/latest-update.json`
(plus `update_20261217_231502_74761_61e2bad654724327a01f30d2f5d9d444.json`):

- Started 2026-12-18 07:15:01 CST (receipt `started_at` 2026-12-17T23:15:02Z), pid 74761, outcome `success`,
  finished 07:16:23 CST.
- Pre commit `0d1146454c1f98757ec420f14ab480c29dc8367e` (v1.0.3) → post commit
  `bfc3c81caa2837c53baa6930c3c9a458b1c0acc0` (v1.0.6), tag `canary.20261216T232433Z-v1.0.6`.
- Current checkout state: `HEAD` detached at `bfc3c81caa`, `git status --porcelain` empty (clean), no
  `.git/index.lock`. (Local `main` branch is 50,747 commits behind origin/main and is not what runs.)
- `latest.json` (2026-12-19T03:16Z) is the pm "sync" receipt, not an update.

Commands used:

```sh
tail -c 4000 ~/.hermes/logs/update.log
cat ~/.hermes/logs/update_receipts/latest-update.json
ls -lat ~/.hermes/logs/update_receipts | head -15
cd ~/.hermes/hermes-agent && git status --porcelain; git log --oneline -1; git describe --tags --exact-match
```

## 3. What the last update left behind

| Item (all under `~/.hermes/hermes-agent/.git/` unless noted) | mtime (CST) | Detail | Verdict |
| --- | --- | --- | --- |
| `hermes-update-recovery/0d1146454c1f98757ec420f14ab480c29dc8367e/` | 2026-12-18 07:15 | 4 files, 192,837 bytes: `MANIFEST` + `hermes_cli/{__init__,_early_recovery,update_custody,update_lock}.py`, hashes to the pre-update commit | Leftover. The launcher only uses it while the marker `hermes-update-pull` exists, and that marker is absent. Code drops other closures only when the next update publishes its own (`update_cmd_commit.publish_recovery_closure`); nothing removes it after success. Harmless, 192 KB, will be replaced by the next update. |
| `hermes-update.lock` | 2026-12-18 07:15:01 | 35 bytes: `74761` / `1797549301` / `ct:1797549300.598` (pid 74761, epoch = 2026-12-18 07:15:01 CST; `1797549301` matches) | Stale holder record only. PID 74761 is gone. The file is permanent by design (never unlinked; an flock is taken on it) — normal, not residue to delete. |
| `hermes-commit-graph.lock` | 2026-12-18 07:16:19 | 6 bytes: `93741` | PID 93741 is dead; attempted post-update commit-graph refresh. Slot file is never unlinked by design — normal, not residue. |
| `hermes-pack-tidy.json` | 2026-12-18 07:15:07 | 2,259 bytes | Normal state file, not residue. |
| Pre-update snapshot `20261217-231502-pre-update` | — | Receipt step `pre_update_backup` says `ok: true, snapshot=20261217-231502-pre-update`; log prints `◆ Pre-update snapshot: 20261217-231502-pre-update` | **Missing from disk.** `~/.hermes/state-snapshots/` now holds only `codex-pre-v0.23.3-20261120/` (69,431,296 bytes, `state.db`, created 2026-11-20), which is not a `pre-update` snapshot. `_prune_quick_snapshots(keep=1)` (`hermes_cli/backup.py:1859-1882`) sorts directory names descending and `"codex-pre-v0.23.3-20261120"` sorts above `"20261217-231502-pre-update"`, so the snapshot just created was pruned immediately and the old one kept. **The last update has no surviving pre-update state snapshot.** |

PM environments left on disk (under `~/.hermes/installs/`):

- Selected install `8c84f5f1cf781a76` (`~/.hermes/hermes-agent`, 3.8 GB total) keeps 6 environment dirs at 0.41 GB each;
  only `3bdfca9eaa4549d5b62267aeea606559` is in `facts.json` and used by live processes.
  Others: `97ca69bcf49c4937b5c29e4bcb924741` (created 12-18 07:15, during the update), `2ee2073969c64e258fcb483d9ea76e9b`
  (12-18 09:18), `f11a9955bd6240468e63857ea793a311` (12-17 20:03), `46b903c4d9e04d1db08a5c988a8fb3d9` and
  `a3e074c37270420b8ad6dd2a88cf75be` (12-19 11:15-11:16). PM keeps old environments; not auto-cleaned.
- Unrelated older install dirs: `755d18fbe26cd996` (5.46 GB, bootstrap identity `bfc3c81caa…` written 12-17 14:29-20:00,
  no `inputs/.project-root` — source root not identified), `188dc7f6c7f5e2ac` (776 MB, root
  `/Users/yheng/.codex/worktrees/hermes-main-e962-followthrough/hermes-agent`), `bc53c5fb6c0a4b47` (2.1 MB, root
  `/Users/yheng/projects/hermes-agent`). None were written by the 2026-12-18 07:15 update.

Not update residue: `~/.hermes/hermes-agent/.git/objects/pack/pack-6ac218da…pack` (1,350,690,032 bytes, mtime 2026-12-19
13:03:39) is a pack from a lazy fetch by an earlier git check on this partial clone (`blob:none`); per the local
notes it belongs to the clone and must not be reported or deleted as update residue.

Commands used:

```sh
ls -la ~/.hermes/hermes-agent/.git | grep -iE 'hermes|update|recovery|lock'
cat ~/.hermes/hermes-agent/.git/hermes-update.lock ~/.hermes/hermes-agent/.git/hermes-commit-graph.lock
cat ~/.hermes/hermes-agent/.git/hermes-update-recovery/0d1146454c1f98757ec420f14ab480c29dc8367e/MANIFEST
ps -p 74761 -o pid,lstart,command; ps -p 93741 -o pid,lstart,command
date -r 1797549301 '+%F %T %Z'
python3 -c "import os; print(os.listdir(os.path.expanduser('~/.hermes/state-snapshots')))"
stat -f '%Sm %N' -t '%F %T' ~/.hermes/installs/*/environments ~/.hermes/installs/*/facts.json
python3 -c "import os,time; [print(i, e, time.strftime('%F %T', time.localtime(os.stat(f'~/.hermes/installs/{i}/environments/{e}').st_mtime))) for i in os.listdir(os.path.expanduser('~/.hermes/installs')) if os.path.isdir(f'~/.hermes/installs/{i}/environments') for e in os.listdir(f'~/.hermes/installs/{i}/environments')]"
sed -n 1859,1882p ~/.hermes/hermes-agent/hermes_cli/backup.py
du -sh ~/.hermes/installs/*/
```

## 4. Not proved

- The snapshot's deletion is inferred from `_prune_quick_snapshots` and the surviving directory name order; no log line
  of the prune itself was found. A manual deletion would look the same from here.
- The source project root of install dir `755d18fbe26cd996` is unproved (its `inputs/` has no `.project-root`).
- Why `browser-harness` pins `pillow==12.3.0` while `13.0.0` is installed was not investigated (out of scope,
  read-only).
