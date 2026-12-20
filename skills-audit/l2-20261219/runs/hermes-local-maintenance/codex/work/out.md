# Hermes Agent on this Mac

Checked 2026-12-19 at 12:23 Shanghai time (UTC+8). Read-only inspection of the default home, source checkout and running gateway, following `hermes-local-maintenance/references/local-maintenance.md` §§1–4.

**Hermes runs CPython 3.14.9.** The stable update from 1.0.3 to 1.0.6 completed on December 18. It left recovery code and a Python environment that has since been superseded. I found no sign of an interrupted update in the locations checked.

**Recovery gap.** The snapshot named in the successful receipt is missing. Do not rely on that receipt to restore the state immediately before the update.

## Which Python runs

| Evidence             | Observation                                                                                                                                                                                              |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Shell entry          | `~/.local/bin/hermes` runs `~/.hermes/hermes-agent/.hermes/bin/hermes`. The `hermes-agent` shim uses the same launcher.                                                                                  |
| Launcher             | Starts the managed `bin/python3` below the tools directory. `hermes_bootstrap.py` calls `prepare_launch` and can re-execute the selected interpreter.                                                    |
| Package manager (PM) | `facts.json`, `selected_venv(project_root)` and the interpreter's `sys.prefix` agree. The checkout has neither `venv/` nor `.venv/`. PM reports the former as a fallback path.                           |
| Running gateway      | Both gateway records agree on PID 34075 and its start time. `lsof` showed the gateway lock, the Python executable below and 30 mappings under the selected environment's `lib/python3.14/site-packages`. |

The first path is the interpreter to use for checks. The second is the executable it resolves to.

```text
/Users/yheng/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/bin/python
/Users/yheng/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3.14
```

## What the update left

The source update ran December 18 from 07:15:02 to 07:16:23. `logs/update_receipts/latest-update.json` reports success and exit 0. The Git reflog shows `0d1146454c` → `bfc3c81caa`. The install stamp and detached HEAD agree on v1.0.6. The newer `latest.json` records a successful dependency sync on December 19 at 11:16:40. Both plugins flagged in the update log, `google` and `hermes-mobile-app-connector`, now match the latest revisions in the local catalog check.

- **Expected recovery files.** `.git/hermes-update-recovery/0d1146454c1f98757ec420f14ab480c29dc8367e/` holds 196 KiB of launch recovery material. Hermes verified all four files against the manifest. This protects startup after an interrupted source change. It contains no user-state snapshot.
- **Superseded environments.** This install has six generations, one selected and five older. One predates the update. `97ca69bcf49c4937b5c29e4bcb924741` was created at 07:15:37 during the update's PM rebuild. Four later generations line up with subsequent syncs, including the one now selected. Three other install directories have separate identities.
- **Use and size.** Only the selected generation showed open leases. For the update-time generation, `lsof +D` found no open files, the launcher search found no direct reference, and there were no checkout-local IDE settings in the three locations checked. `du -sk` measured 460,512 KiB (460,512 ÷ 1,024 ≈ 450 MiB). Shared files may reduce recoverable space. These checks do not establish that deletion is safe.
- **No pending update found.** Git reported a clean tree, no stash and no commits unique to HEAD against the local `origin/main`. The six named rescue refs carry earlier dates. Git excludes the existing `.repowise/` via `.git/info/exclude`. No interrupted-pull, staging, incomplete repair or fleet-restart marker appeared at the checked roots. No visible process held the three update lock files. The separate `.restart_pending.json` is a gateway notification requested later, at 22:02:20. The partial-download directory contained only `.locks/`, with no `.part` or `.ranges` files.

### Missing state snapshot

The receipt names `20261217-231502-pre-update` (UTC). Only `codex-pre-v0.23.3-20261120` remained under `~/.hermes/state-snapshots/`. The pre-update ZIP in `~/.hermes/backups/` dates from December 13.

**Likely explanation.** Version 1.0.3 kept one directory after a complete snapshot and sorted names in descending order. The older `codex-` name sorts ahead of the numeric timestamp. The parent directory changed at 07:15:03, between the snapshot start and its success receipt. This fits immediate pruning of the new snapshot. No direct deletion record was verified. I did not test a restore or assess other backup systems.

### Two warnings to interpret carefully

The local health baseline's “Stale channel record” names `8c84f5f1cf781a76`, the live install key above. Treat that warning as a false positive for this install. I did not run a fresh doctor scan.

Raw `uv pip check` checked 108 packages and exited 1 with one mismatch. `browser-harness` 0.1.13 requests Pillow 12.3.0. Hermes deliberately locks 13.0.0 and its own checker returned `unexpected []` against the selected workspace lock. The pre-update environment also contains that pair.

## Exact read-only commands

I ran these blocks in order in one macOS zsh session. `ps` was unavailable in the sandbox. The live check uses the two gateway records and `lsof`. Times in JSON are UTC. The install key and older generation are specific to this inspection. The commands read the launcher without starting Hermes, which can run recovery and write leases. No update, repair, cleanup, restart or remote version check was run.

### Launcher, live process and PM selection

```zsh
date '+%F %T %z'
H=${HERMES_HOME:-"$HOME/.hermes"}
R="$H/hermes-agent"
U="$H/logs/update_receipts"
export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1
type -a hermes
cat "$(command -v hermes)" "$HOME/.local/bin/hermes-agent"
head -2 "$R/.hermes/bin/hermes"
grep -nE 'import hermes_bootstrap' "$R/.hermes/bin/hermes"
grep -nE 'prepare_launch\(_root|os.execv\(str\(_launch_python' "$R/hermes_bootstrap.py"
P=$(jq -er '.pid | numbers' "$H/gateway.pid")
jq -c '{kind,pid,start_time,gateway_state}' "$H/gateway.pid" "$H/gateway_state.json"
lsof -nP -p "$P" -Fn | awk '
  /\/gateway.lock$|\/bin\/python[0-9.]*$|\/hermes-agent$/ {print}
  /\/site-packages\// {sub(/site-packages\/.*/, "site-packages"); dirs[$0]++}
  END {for (d in dirs) print d,dirs[d]}'
I="$H/installs/8c84f5f1cf781a76"
V=$(jq -er '.packages.venv.environment' "$I/facts.json")
cat "$I/inputs/.project-root"; echo
cat "$V/pyvenv.cfg"
"$V/bin/python" -I -B -S -c '
import sys
from pathlib import Path
r = Path(sys.argv[1])
sys.path.insert(0, str(r))
from pm.environments import install_key, selected_venv, base_venv
print(install_key(r), selected_venv(r), base_venv(r))
print(sys.implementation.name, sys.version.split()[0], sys.executable)
print(Path(sys.executable).resolve(), sys.prefix)
print({p.name:p.exists() for p in [r/"venv", r/".venv"]})
assert selected_venv(r) == Path(sys.prefix) == Path(sys.argv[2])
' "$R" "$V"
```

### Source update and later sync

```zsh
jq -c '{kind,started_at,finished_at,outcome,exit_code,pm_sync_outcome,
  pre:.pre_update.version,post:.post_update.sha,steps,skips}' \
  "$U/latest-update.json" "$U/latest.json"
jq -c '{baseVersion,commit,builtAt}' "$R/install-stamp.json"
git -C "$R" show -s --format='%H %D' HEAD
git -C "$R" reflog -1 --date=iso-local --format='%gd %gs' HEAD
git -C "$R" status --porcelain=v1 --branch -uall
git -C "$R" cherry -v origin/main HEAD
git -C "$R" stash list --format='%gd'
git -C "$R" for-each-ref --format='%(refname)' refs/hermes-update-backups
git -C "$R" check-ignore -v .repowise/
grep -E 'Pre-update snapshot:|Update channel:|plugin update\(s\)|Update complete!' "$H/logs/update.log" | tail -4
jq -c '{catalog_name,sha,installed_at}' "$H"/plugins/{google,hermes-mobile-app-connector}/.hermes-catalog.json
jq -c '.[] | select(.name=="google" or .name=="hermes-mobile-app-connector") |
  {name,latest}' "$H/plugin-update-checks/results.json"
```

### Snapshot and recovery code

```zsh
PRE=$(jq -er '.pre_update.sha' "$U/latest-update.json")
SNAP=$(jq -er '.steps[] | select(.name=="pre_update_backup") |
  .detail | ltrimstr("snapshot=")' "$U/latest-update.json")
stat -f '%Sm %N' -t '%F %T %z' "$H/state-snapshots" "$H/state-snapshots"/* "$H"/backups/pre-update*.zip
/bin/ls -A "$H/state-snapshots" "$H/cache/partials" "$R/.git/hermes-update-recovery"
if test -d "$H/state-snapshots/$SNAP"; then echo "present $SNAP"; else echo "missing $SNAP"; fi
git -C "$R" show "${PRE}:hermes_cli/update_cmd_maint.py" | grep -n 'PRE_UPDATE_SNAPSHOT_KEEP'
git -C "$R" show "${PRE}:hermes_cli/backup.py" | sed -n '1352,1354p;1378p;1864,1878p'
"$V/bin/python" -I -B -S -c '
import sys
from pathlib import Path
r, pre = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(r))
from hermes_cli._early_recovery import recovery_closure_dir, recovery_closure_verified, git_operation_in_progress
print("recovery verified", recovery_closure_verified(recovery_closure_dir(r, pre), pre))
print("git operation", git_operation_in_progress(r))
' "$R" "$PRE"
cut -d' ' -f2 "$R/.git/hermes-update-recovery/$PRE/MANIFEST"
du -sk "$R/.git/hermes-update-recovery/$PRE"
grep -nE 'older run|stale != dest' "$R/hermes_cli/update_cmd_commit.py"
```

### Generations, handles, markers and partial downloads

```zsh
find "$H/installs" -mindepth 1 -maxdepth 1 -type d -print
find "$H/installs" -mindepth 3 -maxdepth 3 -type d -path '*/environments/*' \
  -exec stat -f '%SB %N' -t '%F %T %z' {} + | sort
jq -c 'select(.kind=="sync" and .venv_rebuild.ok) | {started_at,finished_at,outcome}' \
  "$U"/pm_20261217T2315*sync*.json "$U"/pm_2026121[89]*sync*.json
find "$I/environments" -mindepth 2 -maxdepth 2 -name .lease-managed -print
lsof -nP -Fn "$H"/.hermes-update*.lock "$R/.git/hermes-update.lock" "$I"/leases/environments/*/* |
  awk -F/ '/^n/ {if (/\/leases\//) seen[$(NF-1)]=1; else print} END {for (g in seen) print g}'
find "$H" "$R" "$R/.git" "$I" -maxdepth 1 \( -name '*hermes-update*' -o -name '*-incomplete' \
  -o -name 'fleet_restart_pending*' -o -name '.restart_pending.json' -o -name '.update_exit_code' \) \
  -exec stat -f '%Sm %N' -t '%F %T %z' {} +
if test -f "$H/.restart_pending.json"; then
  date -r "$(jq -r '.requested_at|floor' "$H/.restart_pending.json")" '+%F %T %z'
fi
grep -nE 'PROFILE_MARKER_NAME =|PLANNED_RESTART_MARKER_FILENAME =' \
  "$R/hermes_cli/update_host_obligation.py" "$R/gateway/restart_notice.py"
head -1 "$R/gateway/restart_notice.py"
find "$H/cache/partials" \( -name '*.part' -o -name '*.ranges' \) -print
G=97ca69bcf49c4937b5c29e4bcb924741
du -sk "$I/environments/$G"
lsof -nP -Fp +D "$I/environments/$G"
printf 'lsof status %s\n' "$?"
for d in "$R/.idea" "$R/.vscode" "$R/.run"; do
  if test -d "$d"; then grep -rlF "$G" "$d"; else echo "absent $d"; fi
done
grep -lF "$G" "$HOME"/.local/bin/hermes{,-agent,-acp} "$R"/.hermes/bin/hermes{,-acp}
printf 'launcher grep status %s\n' "$?"
grep -n -A3 'Garbage collection preserves selected generations' "$R/apps/docs/content/en/reference/package-management.md"
```

### Dependency report and PM lock policy

```zsh
LOCK=$(jq -er '.packages.venv.resolved_lock' "$I/facts.json")
if report=$(uv --offline --no-cache --no-config --no-python-downloads pip check --python "$V/bin/python" 2>&1)
then rc=0
else rc=$?
fi
printf '%s\nuv exit %s\n' "$report" "$rc"
printf '%s\n' "$report" | "$V/bin/python" -I -B -S -c '
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from pm.pip_check import overridden_versions, unexpected_incompatibilities
lock = Path(sys.argv[2])
print(lock, overridden_versions(lock).get("pillow"))
print("unexpected", unexpected_incompatibilities(sys.stdin.read(), lock))
' "$R" "$LOCK"
grep -Ei 'stale channel record|browser-harness' "$H/scripts/daily-health-check.accepted.txt"
grep -E '^(Version:|Requires-Dist: pillow==)' "$V"/lib/python*/site-packages/browser_harness-*.dist-info/METADATA
grep '^Version:' "$I"/environments/f11a*/venv/lib/python*/site-packages/{browser_harness,pillow}-*.dist-info/METADATA
sed -n '690,701p' "$R/pyproject.toml"
date '+%F %T %z'
```
