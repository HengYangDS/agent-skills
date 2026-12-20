# Hermes Agent local install check (read-only)

Read at 2026-12-19 16:09–16:20 +0800 (local time). Nothing was updated, installed, deleted or
moved. Only this file was written. All git reads used `GIT_NO_LAZY_FETCH=1` because the checkout is
a partial clone (`remote.origin.partialclonefilter = blob:none`).

## 1. Which Python Hermes really runs

The launcher chain is:

1. `~/.local/bin/hermes` — shim: `exec /Users/yheng/.hermes/hermes-agent/.hermes/bin/hermes "$@"`
2. `~/.hermes/hermes-agent/.hermes/bin/hermes` — generated launcher that execs
   `/Users/yheng/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -c '…'`
   (toolchain CPython 3.14.9), inserts `/Users/yheng/.hermes/hermes-agent` on `sys.path`, imports
   `hermes_bootstrap`, then runs `hermes_cli.main`.
3. `hermes_bootstrap` activates the dependency environment PM committed in
   `~/.hermes/installs/8c84f5f1cf781a76/facts.json`. That checkout path resolves to install key
   `sha256("/Users/yheng/.hermes/hermes-agent")[:16] = 8c84f5f1cf781a76`.

The Python that actually runs Hermes code:

- Interpreter executable: `/Users/yheng/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3`
- Virtual environment: `/Users/yheng/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv`
  (`venv/bin/python` is a symlink to the toolchain Python above; `pyvenv.cfg`: CPython 3.14.9,
  `uv = 0.13.5`, `include-system-site-packages = false`).
- Inside that venv, `sys.executable` is the venv's `bin/python`, `sys.prefix` is the venv,
  `sys.base_prefix` is the toolchain Python, version 3.14.9.
- There is no repo-local `~/.hermes/hermes-agent/venv` or `.venv`; PM's `base_venv()` returns
  `/Users/yheng/.hermes/hermes-agent/venv`, which does not exist. Do not use it.

Evidence:

- `~/.local/bin/hermes --print-runtime-command` printed the toolchain python + `-I -c` bootstrap
  command.
- PM query with the toolchain Python returned
  `selected: /Users/yheng/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv`.
- `hermes doctor` (read-only, no `--fix`) printed:
  `✓ Python 3.14.9` and
  `✓ Runtime venv staged (/Users/yheng/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv) (active in this process)`.
- Live process at the end of the check: gateway PID 48849 (`python3 -m hermes_cli.main --profile
  default gateway run --quiet --idle-exit --sessions-only`, started Sat Dec 19 15:57:11 2026;
  launchd label `com.nousresearch.hermes.runtime.b9fc2694c0cb`). `lsof -p 48849` shows native
  modules loaded only from that venv's `site-packages`, and it holds lease
  `.../leases/environments/3bdfca9eaa4549d5b62267aeea606559/605d2aa4c8324873a2ce567da0271cac`.
  Earlier in the check a second Hermes process PID 19791 ran from the same venv and held lease
  `.../3bdfca9eaa4549d5b62267aeea606559/5d141f4607134bccae3b205cfa41950f`; it exited before the
  end. That lease file remains on disk without a holder.

Compatibility check on the runtime venv (`uv pip check`): 108 packages checked, 1 incompatibility:

```
The package `browser-harness` requires `pillow==12.3.0`, but `13.0.0` is installed
```

(`uv` on PATH is `/opt/homebrew/bin/uv` 0.14.0.) Per the maintenance notes, do not pip-install into
this venv to fix it; it changes only when upstream changes the pin and `hermes update` lands it.

## 2. The last update

Last `hermes update` record: `~/.hermes/logs/update_receipts/latest-update.json` and the tail of
`~/.hermes/logs/update.log`.

- Started 2026-12-18 07:15:01 +0800 (`2026-12-17T23:15:02Z`), `argv: ["-c","update","--yes"]`,
  PID 74761, outcome `success`, exit 0.
- Version v1.0.3 (`0d1146454c1f98757ec420f14ab480c29dc8367e`) → v1.0.6
  (`bfc3c81caa2837c53baa6930c3c9a458b1c0acc0`).
- Checkout is clean (`git status --porcelain` empty), detached HEAD at `bfc3c81caa`, no local
  commits absent from `origin/main` (`git cherry -v origin/main` empty). `origin/main` ref is
  `f0ae419c8400c67707f5069abc44b2ced2707cc5` (2026-12-18 15:50 -0500), 1327 commits ahead of the
  checkout; that is `main`, not the stable channel the install follows.
- `hermes update --check` (read-only) today printed `→ Update channel: stable` and then failed:
  `Command '['git', 'ls-remote', '--tags', 'origin', 'refs/tags/v1.0.7', 'refs/tags/v1.0.7^{}']'
  timed out after 60 seconds` (exit 1). Whether a newer stable release exists is therefore
  unproved from this run.

## 3. What the last update left behind

### 3.1 Missing pre-update snapshot (finding)

The update log and receipt both say a pre-update snapshot was taken:

```
◆ Pre-update snapshot: 20261217-231502-pre-update
"pre_update_backup": {"ok": true, "detail": "snapshot=20261217-231502-pre-update"}
```

That snapshot directory is **not** in `~/.hermes/state-snapshots/`. The directory contains only
`codex-pre-v0.23.3-20261120/state.db` (from 2026-11-20, 66 MB, i.e. an old version). The
`state-snapshots` directory itself has mtime `2026-12-18 07:15:03` (it was modified at update time).

Likely cause (from reading the code, not reproduced): `create_quick_snapshot` calls
`_prune_quick_snapshots(root, keep=_PRE_UPDATE_SNAPSHOT_KEEP)` with `_PRE_UPDATE_SNAPSHOT_KEEP = 1`
(`hermes_cli/update_cmd_maint.py:32`), and `_prune_quick_snapshots`
(`hermes_cli/backup.py:1859`) sorts directory names descending and deletes everything after
`dirs[keep:]`. With `keep=1`, `"codex-pre-v0.23.3-20261120"` sorts above
`"20261217-231502-pre-update"`, so the snapshot just created was pruned and the older one kept.
Consequence: this update left no restore point on disk. Nothing was deleted or changed here.

### 3.2 Update recovery closure and lock files (present; normal for this design)

- `~/.hermes/hermes-agent/.git/hermes-update-recovery/0d1146454c1f98757ec420f14ab480c29dc8367e/`
  (mtime 2026-12-18 07:15:23) holds `MANIFEST` plus `hermes_cli/__init__.py`,
  `hermes_cli/_early_recovery.py`, `hermes_cli/update_custody.py`, `hermes_cli/update_lock.py`.
  `publish_recovery_closure` (`hermes_cli/update_cmd_commit.py:318`) writes this before the
  update moves the tree and drops an older run's closure only when the next update publishes its
  own. The launcher runs it only while the interrupted-pull marker `.git/hermes-update-pull` is
  present; that marker is absent, so the closure is inactive. It is kept by design, not a crash
  leftover to delete blindly.
- `~/.hermes/hermes-agent/.git/hermes-update.lock` (35 bytes: `74761`, `1797549301`,
  `ct:1797549300.598`) exists, but no process holds it (`lsof .git/hermes-update.lock` empty; PID
  74761 is not running). Its inode is the kernel-lock file the update uses; the file persisting
  after release is normal.
- No `~/.hermes/.hermes-update-in-progress` marker: absent. No `source-completion-pending`,
  `publication.json`, `.staging-*`, `.previous-*`, or `.partial` entries under the install,
  `~/.hermes/tools`, `~/.hermes/state-snapshots`, or `~/.hermes/cache`.

### 3.3 Superseded dependency generations (main disk residue)

Under the active install `~/.hermes/installs/8c84f5f1cf781a76/environments/` there are six
generations, ~450 MB each (3.8 GB total). `facts.json` selects only `3bdfca9eaa4549d5b62267aeea606559`
(mtime 2026-12-19 11:16:40):

| Generation | `.lease-managed` mtime (directory mtime is ~10–20 s earlier) | Lease file(s) | Lease held now | ~Size |
| --- | --- | --- | --- | --- |
| `3bdfca9eaa4549d5b62267aeea606559` (selected) | Dec 19 11:16:40 | 2 (`605d…`, `5d14…`) | `605d…` held by gateway PID 48849; `5d14…` not held | 450 MB |
| `a3e074c37270420b8ad6dd2a88cf75be` | Dec 19 11:16:20 | none | — | 450 MB |
| `46b903c4d9e04d1db08a5c988a8fb3d9` | Dec 19 11:15:55 | none | — | 450 MB |
| `2ee2073969c64e258fcb483d9ea76e9b` | Dec 18 09:18:59 | `8cea…` | no | 450 MB |
| `97ca69bcf49c4937b5c29e4bcb924741` | Dec 18 07:15:45 (created by this update's dependency sync) | `ce3b…` | no | 450 MB |
| `f11a9955bd6240468e63857ea793a311` | Dec 17 20:03:49 | none | — | 448 MB |

Facts:

- `fact`: PM's own `collect_generations` (`hermes_cli/runtime_state.py:264`) removes unselected
  lease-managed generations only when no lease is held and the `.lease-managed` marker is at least
  24 h old (`min_age_seconds=86400`). By that rule, on 2026-12-19 16:10 the three generations older
  than 24 h with no held lease (`f11a…`, `97ca…`, `2ee2…`, ~1.35 GB) are eligible to be reclaimed;
  `46b9…` and `a3e0…` are ~4.9 h old and become eligible after about 2026-12-20 11:16.
- `fact`: two lease files for unselected generations remain on disk with no holder: 
  `leases/environments/2ee2073969c64e258fcb483d9ea76e9b/8cea3530d2554c49b936a49f49575634`
  (mtime Dec 19 11:15:03) and
  `leases/environments/97ca69bcf49c4937b5c29e4bcb924741/ce3b7a549a364329ab2c5255a5cb6eb0`
  (mtime Dec 18 07:16:09). `lsof` shows neither is open.
- `fact`: PM sync receipts show after the update a sync at Dec 18 09:18:46 (producing `2ee2…`),
  and today three syncs at 11:15:38, 11:16:07 and 11:16:26 (producing `46b9…`, `a3e0…`, `3bdf…`);
  the 11:16:01 sync reported `venv_rebuild.ok=false, reason "already in sync"`. These later syncs
  are not from the Dec 18 update itself, but their superseded generations are the same residue.
- `not run`: no `hermes pm gc` or manual deletion was executed; the reclaim commands are listed
  below only as next steps for the owner.

### 3.4 Pending plugin updates announced by the update

The update log ends with: `2 plugin update(s) from the new catalog in this profile: google,
hermes-mobile-app-connector … now: hermes plugins update`. Nothing has been applied. The latest
plugin-check receipt (`pm_20261219T031527Z-plugin-check-43575-….json`, 2026-12-19 11:15:27 local)
reports `updates-available`: `google`, `homeassistant`, `memory-wiki`, `qqbot`, `weixin`, `xchat`
have an update; `hermes-mobile-app-connector`, `ponytail`, `superpowers`, `wecom` are current;
`omh`, `orca-status`, `rtk-rewrite` have "no provenance; not auto-updatable".

### 3.5 Other state on disk (not from the last update; for context)

- Three other install-state directories under `~/.hermes/installs/`, each keyed by another
  checkout path:
  - `188dc7f6c7f5e2ac` — key of `/Users/yheng/.codex/worktrees/hermes-main-e962-followthrough/hermes-agent`
    (exists, HEAD `770082908fa`, 2026-11-18); 823 MB, one generation from 2026-11-16.
  - `755d18fbe26cd996` — key of `/Applications/Hermes Agent.app/Contents/Resources/agent-payload/hermes-agent`
    (Desktop app sealed payload; bootstrapped 2026-12-17 14:29); 5.8 GB, five generations from
    Dec 17 14:29–19:59.
  - `bc53c5fb6c0a4b47` — key of `/Users/yheng/projects/hermes-agent` (exists, HEAD `ac0cfa7db94`);
    2.4 MB, only `pm-runtime/`.
  These predate or are independent of the CLI's Dec 18 update.
- `~/.hermes/backups/pre-update-2026-12-13-194922.zip` — 1.3 GB full backup from the 2026-12-13
  update, not the last one.
- `~/.hermes/cache/partials/` contains no `.part` or `.ranges` files (no partial model download);
  it has 26 stale 0-byte lock files under `.locks/` (oldest Sep 30).
- `hermes doctor` warnings (2026-12-19): `~/.hermes/cache/pnpm/` is 1.4 GB and
  `~/.hermes/cache/uv/` is 1.2 GB, both outside every pruner; missing optional packages/API
  keys/OAuth are expected on this keyless local setup. `hermes pm doctor` reported only optional
  tool gaps (`llamacpp-metal: outdated`, several "not installed"); runtime tools python 3.14.9 and
  uv 0.13.5 are current.
- Checkout ignored directories include build output from the update (`ui-tui/dist`, mtime Dec 18
  07:16:07) and pre-existing foreign/tool dirs (`.repowise/`, `.serena/`, `.omx/`, `.codex/`);
  `.repowise/`, `.omx/`, `.serena/` entries are already in `.git/info/exclude`. No non-ignored
  untracked files exist.

## 4. Exact commands used

```sh
# Launcher chain and runtime command
cat ~/.local/bin/hermes
cat ~/.hermes/hermes-agent/.hermes/bin/hermes
~/.local/bin/hermes --print-runtime-command

# PM selection (run with the toolchain Python, -I so nothing is imported from cwd)
/Users/yheng/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -c \
  "import sys; sys.path.insert(0,'/Users/yheng/.hermes/hermes-agent'); from pathlib import Path; from pm.environments import selected_venv, base_venv; r=Path('/Users/yheng/.hermes/hermes-agent'); print('selected:', selected_venv(r)); print('base:', base_venv(r))"

# Install key and venv identity
/Users/yheng/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -c \
  "import hashlib; print(hashlib.sha256(b'/Users/yheng/.hermes/hermes-agent').hexdigest()[:16])"
cat ~/.hermes/installs/8c84f5f1cf781a76/facts.json
cat ~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/pyvenv.cfg
readlink ~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/bin/python
/Users/yheng/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/bin/python -I -c \
  "import sys; print(sys.executable); print(sys.prefix); print(sys.base_prefix); print(sys.version.split()[0])"
ls -ld ~/.hermes/hermes-agent/venv ~/.hermes/hermes-agent/.venv

# Live processes, loaded site-packages, and leases
ps -axo pid,lstart,command | grep -E 'hermes_cli|\.hermes/bin/hermes' | grep -v grep
lsof -p 48849 2>/dev/null | grep site-packages | awk '{print $NF}' | sed 's#/site-packages/.*#/site-packages#' | sort -u
lsof 2>/dev/null | grep 'installs/8c84f5f1cf781a76/leases/environments'
lsof ~/.hermes/installs/8c84f5f1cf781a76/leases/environments/2ee2073969c64e258fcb483d9ea76e9b/*
lsof ~/.hermes/installs/8c84f5f1cf781a76/leases/environments/97ca69bcf49c4937b5c29e4bcb924741/*

# Compatibility and doctor (all read-only; doctor without --fix)
uv pip check --python /Users/yheng/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/bin/python
NO_COLOR=1 TERM=dumb ~/.local/bin/hermes doctor
NO_COLOR=1 TERM=dumb ~/.local/bin/hermes pm doctor
~/.local/bin/hermes update --check

# Update record and log
cat ~/.hermes/logs/update_receipts/latest-update.json
tail -60 ~/.hermes/logs/update.log

# Checkout state (GIT_NO_LAZY_FETCH=1 prevents fetching old blobs from the partial clone)
cd ~/.hermes/hermes-agent
GIT_NO_LAZY_FETCH=1 git status --porcelain
GIT_NO_LAZY_FETCH=1 git rev-parse --abbrev-ref HEAD
GIT_NO_LAZY_FETCH=1 git log -1 --format='%H %ci %s'
GIT_NO_LAZY_FETCH=1 git log -1 --format='%H %ci %s' origin/main
GIT_NO_LAZY_FETCH=1 git rev-list --count bfc3c81caa..origin/main
GIT_NO_LAZY_FETCH=1 git cherry -v origin/main
GIT_NO_LAZY_FETCH=1 git reflog --date=iso -4
GIT_NO_LAZY_FETCH=1 git config --get remote.origin.partialclonefilter
GIT_NO_LAZY_FETCH=1 git worktree list
GIT_NO_LAZY_FETCH=1 git status --porcelain --ignored=matching | grep '^!!'
cat .git/info/exclude

# Update leftovers
ls -la .git/hermes-update-recovery/0d1146454c1f98757ec420f14ab480c29dc8367e/
cat .git/hermes-update-recovery/0d1146454c1f98757ec420f14ab480c29dc8367e/MANIFEST
cat .git/hermes-update.lock
lsof .git/hermes-update.lock
ls -la ~/.hermes/.hermes-update-in-progress            # absent
stat -f '%Sm %N' ~/.hermes/state-snapshots ~/.hermes/state-snapshots/*
find ~/.hermes/state-snapshots -maxdepth 2 -print
stat -f '%Sm %z %N' ~/.hermes/hermes-agent/.git/hermes-update.lock \
  ~/.hermes/hermes-agent/.git/hermes-pack-tidy.json ~/.hermes/hermes-agent/.git/hermes-commit-graph.lock

# Dependency generations and disk sizes
stat -f '%Sm %N' ~/.hermes/installs/8c84f5f1cf781a76/environments/*/
for d in ~/.hermes/installs/8c84f5f1cf781a76/environments/*/; do
  echo "$(basename $d) lease-managed=$(stat -f '%Sm' "$d/.lease-managed" 2>/dev/null || echo missing)"
done
du -sh ~/.hermes/installs/8c84f5f1cf781a76/environments/* ~/.hermes/installs/*
for f in ~/.hermes/installs/8c84f5f1cf781a76/leases/environments/*/*; do
  echo "$f $(stat -f '%Sm %z' "$f")"
done

# Plugin-check receipts (names with update_available)
/Users/yheng/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3 -I -c \
  "import json; d=json.load(open('/Users/yheng/.hermes/logs/update_receipts/pm_20261219T031527Z-plugin-check-43575-1c8d084b8359467296070df0f2b88c23.json')); [print(p.get('name'), 'update' if p.get('update_available') else 'ok') for p in d.get('plugin_checks') or []]"

# Partials and other installs
ls -la ~/.hermes/cache/partials ~/.hermes/cache/partials/.locks
find ~/.hermes/models ~/.hermes/cache -maxdepth 4 \( -name '*.part' -o -name '*.ranges' \)
stat -f '%Sm %N' ~/.hermes/installs/*/
git -C /Users/yheng/.codex/worktrees/hermes-main-e962-followthrough/hermes-agent log -1 --format='%h %ci'
git -C /Users/yheng/projects/hermes-agent rev-parse --short HEAD
```

## 5. Suggested next steps (for the owner; none run here)

- Reclaim the three old dependency generations with `~/.local/bin/hermes pm gc` (it runs
  `collect_generations`, which skips the selected, leased and day-young ones). Expected to remove
  about 1.35 GB now; `46b9…` and `a3e0…` only after about 2026-12-20 11:16. Do not delete
  generations by hand while leases or live processes are in play.
- If plugin updates are wanted: `~/.local/bin/hermes plugins update` (not run; mutates plugins).
- The missing pre-update snapshot means there is no restore point for v1.0.6; if one is wanted,
  take a new quick snapshot (`hermes backup --quick` — not run). The leftover
  `state-snapshots/codex-pre-v0.23.3-20261120/` is from Nov 20 and could be pruned later per the
  notes, but only after deciding; it is the only snapshot present.
- Retest `hermes update --check` when the network reaches `github.com` (the check timed out on
  `git ls-remote`); it writes no state.

## 6. Unproved / limits

- The snapshot-pruning explanation is an inference from the source code and directory mtimes; the
  prune was not reproduced on this machine (reproducing would write files).
- Whether a newer stable release exists is unproved: the channel check timed out.
- Whether `hermes pm gc` actually removes exactly the three listed generations was not run; the
  claim rests on `collect_generations`' rules (selected / held lease / 24 h age).
- Whether the `Hermes Agent.app` payload install (`755d…`) or the Codex worktree install
  (`188dc…`) is currently used was not checked for running processes beyond the `lsof`/`ps` scan
  above (only the active `8c84…` install's gateway was live).
- PID 19791 (a Hermes process on the same venv) exited during the check; process state is a
  point-in-time reading (16:09–16:20 local).
