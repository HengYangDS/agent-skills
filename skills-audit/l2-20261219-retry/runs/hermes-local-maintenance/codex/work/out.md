# Hermes Agent on this Mac

Read-only inspection of the default installation on 2026-12-19, 16:10:59–16:11:04 Shanghai time (UTC+08). Times below are local. The commands print receipt timestamps in UTC.

**Hermes 1.0.6 is running on CPython 3.14.9.** The last source update completed. Its Python environment remains on disk after a later dependency sync replaced it. I found no interrupted update or pending update restart. **The pre-update state snapshot named in the success receipt is missing.** The recovery code still present cannot replace that snapshot.

## Which Python runs

- The shell resolves `hermes` to `/Users/yheng/.local/bin/hermes`. It executes `/Users/yheng/.hermes/hermes-agent/.hermes/bin/hermes`, which starts the Hermes toolchain with `python3 -I` and imports `hermes_bootstrap`.
- The Hermes package manager (PM) selects `/Users/yheng/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559/venv/bin/python`. Its `sys.prefix` matches the selected venv. Both launcher and venv resolve to `/Users/yheng/.hermes/tools/python-3.14.9+20261021-darwin-arm64/bin/python3.14`. Neither checkout-local `venv/` nor `.venv/` exists.
- Gateway PID 48849 and its recorded start time agreed across both gateway records. `lsof` showed that binary, the gateway lock and socket, a lease on the selected environment and 21 open files under its `lib/python3.14/site-packages`. The local health baseline's “Stale channel record” names this **active** installation. Removing its channel record would target the running install.
- `uv pip check` checked 108 packages and exited 1. Its only finding was `browser-harness` 0.1.13 requiring Pillow 12.3.0 while 13.0.0 is installed. Both revisions explicitly pin 13.0.0. Hermes's own check against `uv.lock` returned `unexpected []`, consistent with the local baseline. This establishes the intended override. Browser behavior was not tested.

## What the last update left

The latest source update in `logs/update_receipts/latest-update.json` ran on Dec 18 from 07:15:02 to 07:16:23, moving 1.0.3 (`0d1146454c`) to 1.0.6 (`bfc3c81caa`). It exited 0 and recorded that the gateway already served the target code, so it skipped restart. The Git reflog confirms the move. HEAD, install stamp, bootstrap commit and live gateway agree. The checkout is clean and detached. The bootstrap receipt retains an older branch label, `v0.21.6`, because `hermes_cli/source_stamp.py` carries that field forward when detached. The newer `latest.json` records a PM sync at 11:16:40 on Dec 19.

**Superseded environments.** Under the active install's `environments/` there are six generations, one selected and five superseded. The times come from the PM completion markers. Only one falls within the update window.

| Local completion             | Generation prefix      | Relation to the source update             |
| ---------------------------- | ---------------------- | ----------------------------------------- |
| Dec 17 20:03:49              | `f11a9955`             | Predates it                               |
| Dec 18 07:15:45              | `97ca69bc`             | Matches its dependency step to the second |
| Dec 18 09:18:59              | `2ee20739`             | Later sync                                |
| Dec 19 11:15:55 and 11:16:20 | `46b903c4`, `a3e074c3` | Later syncs                               |
| Dec 19 11:16:40              | `3bdfca9e`             | Selected and in use                       |

I judge `97ca69bcf49c4937b5c29e4bcb924741` very likely to be the update's environment. Its core lock matches the checkout byte for byte and the sync receipt ended at the same second. The receipt does not name a generation. `du -sk` measured 460,512 KiB (460,512 ÷ 1,024 ≈ 449.7 MiB), which does not establish how much space deletion would free. A lease file remains. No open handle or held lease was visible for it, and the checked launchers, JetBrains SDK tables and VS Code user settings had no direct generation reference. Only the selected generation showed open files and leases. PM's default cleanup criteria include a marker at least 86,400 seconds old and no active lease. This inspection cannot prove every possible consumer is gone or establish safe deletion.

**Expected retained files.** `.git/hermes-update-recovery/0d1146454c1f98757ec420f14ab480c29dc8367e` holds 196 KiB of recovery code. Hermes verified its manifest. The updater retains one such copy for interrupted checkout recovery. The update lock files remain. `lsof` returned no matches (exit 1) for those files or the older environment tree. No pull marker, incomplete repair, PM publication journal, completion retry, pending restart, swap remnants, update temporary directory, Git stash or partial model download surfaced in the locations checked. The backup refs predate this update.

**Separate from the update.** The `blob:none` partial clone has a 1,350,690,032-byte Git pack with a matching `.promisor` file dated Dec 19 at 13:03:39. Git reports zero garbage. The pack belongs to the clone. The excluded `.repowise/` index predates the update. Neither is evidence of an interrupted update.

## Recovery gap

The receipt records `20261217-231502-pre-update` as saved, but `~/.hermes/state-snapshots/` contains only `codex-pre-v0.23.3-20261120`. The pre-update ZIP under `~/.hermes/backups/` dates to Dec 13. Do not rely on either as the Dec 18 recovery point.

I judge automatic pruning the likely explanation. The pre-update revision requests one snapshot and sorts eligible directories by descending name after a complete capture. With the observed names, `codex-pre-…` sorts ahead of `20261217-…`. That would discard the newly created snapshot. The exact removal event and recoverability from any other backup remain unverified.

## Exact verification commands

I followed the runtime, partial-clone and residue checks in `~/.codex/skills/hermes-local-maintenance/references/local-maintenance.md` §§1–4. Run these blocks in order in one macOS zsh session. They reproduce the final verification pass. The last block names the specific older generation inspected here. They read the launcher without starting Hermes. Git lazy fetch and optional writes were disabled. The PM probes use the installed functions with the checkout path required by this version. I ran no update, repair, cleanup, restart or restore. Only this report was written.

### Set the local paths and read-only options

```zsh
set -o pipefail
H=${HERMES_HOME:-$HOME/.hermes}
R=$H/hermes-agent
export GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_TERMINAL_PROMPT=0 GIT_PAGER=cat
export PYTHONDONTWRITEBYTECODE=1 TZ=Asia/Shanghai
cd "$R" || exit 1
D=$H/logs/update_receipts
U=$D/latest-update.json
B=$(awk 'NR==2 && $1=="exec" {print $2}' .hermes/bin/hermes)
I=$("$B" -I -B -S -c '
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from pm.environments import install_state_dir
print(install_state_dir(Path.cwd()))
') || exit 1
V=$(jq -er '.packages.venv.environment' "$I/facts.json") || exit 1
P=$(jq -er '.pid | numbers' "$H/gateway.pid") || exit 1
PRE=$(jq -er '.pre_update.sha' "$U") || exit 1
```

### Trace the executable and the live gateway

```zsh
date '+%F %T %z'
type -a hermes
cat "$HOME/.local/bin/hermes"
sed -n '1,2p; /import hermes_bootstrap/p' .hermes/bin/hermes
grep -nE 'prepare_launch\(_root|os.execv\(str\(_launch_python|activate_dependencies\(_root' hermes_bootstrap.py
printf 'install=%s\nvenv=%s\n' "$I" "$V"
ls -l "$V/bin/python"
realpath "$V/bin/python" "$B"
"$V/bin/python" -I -B -S -c '
import sys
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root))
from pm.environments import selected_venv, base_venv, project_python, site_packages
print(sys.implementation.name, sys.version, sys.executable, sys.prefix)
for name, path in (("selected", selected_venv(root)), ("base", base_venv(root)),
                   ("dotvenv", root / ".venv"), ("packages", site_packages(selected_venv(root)))):
    print(name, path, "exists", path.is_dir())
assert Path(sys.executable) == project_python(root)
'
jq -c '{kind,pid,start_time,hermes_home,gateway_state,code_version,code_sha,updated_at}' "$H"/gateway{.pid,_state.json}
lsof -nP -p "$P" -Fn | awk '
/\/bin\/python|\/gateway\.(lock|sock)$|\/leases\/environments\// {print}
/\/site-packages\// {sub(/\/site-packages\/.*/, "/site-packages"); count[$0]++}
END {for (d in count) print d, count[d]}'
uv --version
```

### Check dependencies and the project's override

```zsh
check=$(uv pip check --offline --no-cache --no-config --no-python-downloads --python "$V/bin/python" 2>&1)
rc=$?
printf 'uv exit %s\n%s\n' "$rc" "$check"
printf '%s\n' "$check" | "$B" -I -B -S -c '
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from pm.pip_check import unexpected_incompatibilities, overridden_versions
lock = Path("uv.lock")
print("locked Pillow", overridden_versions(lock).get("pillow"))
print("unexpected", unexpected_incompatibilities(sys.stdin.read(), lock))
'
grep -iE '^(Name|Version):|^Requires-Dist: pillow' "$V"/lib/python*/site-packages/browser_harness-*.dist-info/METADATA
sed -n '690,701p' pyproject.toml
git --no-lazy-fetch show "${PRE}:pyproject.toml" | grep -iE '^ +".*(pillow==|browser-harness==)'
grep -iE 'stale channel record|browser-harness' "$H/scripts/daily-health-check.accepted.txt"
```

### Compare the receipts, checkout and Git storage

```zsh
date '+%F %T %z'
jq -c '{kind,started_at,finished_at,outcome,exit_code,pre_update,post_update,stages,skips,pm_sync_outcome,pm_exit_code,pm_venv_rebuild,steps}' "$U"
jq -c '{kind,finished_at,outcome,exit_code}' "$D/latest.json"
jq -sr 'max_by(.finished_at) | [.finished_at,.post_update.sha,.outcome] | @tsv' "$D"/update_*.json
jq -c '{displayVersion,source,commit,branch,dirty}' install-stamp.json
jq -c '{pinnedCommit,pinnedBranch,completedAt}' .hermes-bootstrap-complete
grep -nE 'pinnedBranch|pinnedCommit' hermes_cli/source_stamp.py
git config --get remote.origin.partialclonefilter
git rev-parse HEAD
git reflog -1 --date=iso --format='%h %gd %gs'
git -c core.fsmonitor=false status --porcelain=v1 -b
printf '\nstatus exit %s\n' "$?"
git for-each-ref --format='%(refname) %(objectname:short)' refs/hermes-update-backups refs/stash
git count-objects -vH
stat -f '%Sm %z %N' -t '%F %T' .git/objects/pack/*.{pack,promisor} | sort -k3,3nr
git check-ignore -v .repowise/
stat -f '%Sm %N' -t '%F %T' .repowise
```

### Verify recovery files and look for unfinished work

```zsh
"$B" -I -B -S -c '
import sys
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root))
from hermes_cli._early_recovery import git_operation_in_progress, recovery_closure_dir, recovery_closure_verified
from hermes_cli.update_host_obligation import host_obligation_path, host_obligation_present
pre = sys.argv[1]
folder = recovery_closure_dir(root, pre)
print("Git operation", git_operation_in_progress(root))
print("host restart", host_obligation_path(), host_obligation_present())
print("recovery", folder, recovery_closure_verified(folder, pre))
' "$PRE"
find .git/hermes-update-recovery -maxdepth 1 -mindepth 1 -print
grep -nE 'older run|stale in dest.parent' hermes_cli/update_cmd_commit.py
grep -n 'stable inode' hermes_cli/update_lock.py
for f in .git/hermes-update-pull{,.claim} .git/index.lock .update-incomplete .lazy-refresh-incomplete \
  "$I"/{.repair-incomplete,source-completion-pending,source-completion-attempts,publication.json} \
  "$H"/{.hermes-update-in-progress,.hermes-update-paused-gateways,fleet_restart_pending,serve_restart_pending}; do
  if [[ -e $f || -L $f ]]; then echo "present $f"; else echo "absent $f"; fi
done
find . -maxdepth 1 -name '*.hermes-update-*' -print
find "$D" -maxdepth 1 \( -name 'post_swap_*' -o -name '*.tmp' \) -print
/bin/ls -laT .git/hermes-*.lock "$H"/.hermes-update*.lock "$H/cache/partials"
lsof -nP -Fpcn .git/hermes-*.lock "$H"/.hermes-update*.lock
printf 'lock lsof exit %s\n' "$?"
for tmp in "${TMPDIR:-/tmp}" /private/tmp; do
  matches=("$tmp"/hermes-(completion|syntax-check|update)-*(N))
  printf '%s: %d matching temporary entries\n' "$tmp" "${#matches}"
  if (( ${#matches} )); then printf '%s\n' "${matches[@]}"; fi
done
grep -n 'TemporaryDirectory\|mkdtemp' hermes_cli/{update_cmd,update_completion,update_cmd_zip}.py
```

### Check the recorded snapshot and the old retention rule

```zsh
S=$(jq -er '.steps[] | select(.name=="pre_update_backup") | .detail | sub("^snapshot=";"")' "$U")
printf 'receipt snapshot: %s\n' "$S"
/bin/ls -laT "$H/state-snapshots"
test -d "$H/state-snapshots/$S" && echo present || echo absent
/bin/ls -ldT "$H"/backups/pre-update-*
git --no-lazy-fetch show "${PRE}:hermes_cli/update_cmd_maint.py" | grep -nE 'PRE_UPDATE_SNAPSHOT_KEEP|keep=_PRE_UPDATE|label="pre-update"'
git --no-lazy-fetch show "${PRE}:hermes_cli/backup.py" | sed -n '1344,1355p;1859,1880p'
printf '%s\n' "$S" "$H"/state-snapshots/*(/N:t) | LC_ALL=C sort -r
```

### Compare environments, open files and direct references

```zsh
stat -f '%Sm %N' -t '%F %T' "$I"/environments/*/.lease-managed | sort
jq -rc 'select(.kind=="sync" and .venv_rebuild.ok) | [.started_at,.finished_at,.outcome] | @tsv' "$D"/pm_*.json | sort | tail -6
find "$I/environments" -mindepth 2 -maxdepth 2 -name .leases -print
find "$I/leases/environments" -type f -print
lsof -nP -u "$(id -un)" -Fpn | awk -v d="$I/" '
/^p/ {pid=substr($0,2)}
index($0,"n"d)==1 {
  s=substr($0,length(d)+2)
  if (s ~ /^(leases\/)?environments\//) {
    sub(/environments\//,"",s); split(s,a,"/")
    print pid,a[1],(a[1]=="leases"?a[2]:"files")
  }
}' | sort -u
refs=("$HOME"/.local/bin/hermes* .hermes/bin/* ./hermes .idea(N) .vscode(N)
      "$HOME/Library/Application Support/JetBrains"/*/options/jdk.table.xml(N)
      "$HOME/Library/Application Support/Code/User/settings.json"(N))
printf '%s\n' "${refs[@]}"
grep -rnHEo "$(printf '%s\n' "$I"/environments/* | awk -F/ '{print $NF}' | paste -sd '|' -)" "${refs[@]}"
printf 'direct generation references, grep exit %s\n' "$?"
sed -n '264,271p;285,303p' hermes_cli/runtime_state.py
```

### Measure and check the update-time environment

```zsh
G=$I/environments/97ca69bcf49c4937b5c29e4bcb924741
du -sk "$G" "$R/.git/hermes-update-recovery/$PRE"
cmp -s "$G/workspace/core-uv.lock" uv.lock
printf 'update environment core lock comparison exit %s\n' "$?"
lsof -nP -Fpcn +D "$G" | awk '/^p[0-9]+$/ {p++} /^n/ {n++} END {print p+0,"PIDs",n+0,"open names"}'
printf 'lsof and awk exits %s\n' "${pipestatus[*]}"
date '+%F %T %z'
```
