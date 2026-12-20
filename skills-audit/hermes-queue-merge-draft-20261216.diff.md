# Merged drafts for the Hermes approval queue (not applied)

Base: the live skills under ~/.hermes/skills at 2026-12-16 21:2x. Apply = copy these files over the live ones; the 17 queue entries are then discarded.

```diff
--- live/git-history-backup/SKILL.md
+++ draft/git-history-backup/SKILL.md
@@ -1,6 +1,6 @@
 ---
 name: git-history-backup
-description: Use when commits no remote has need backup or restore.
+description: Use when local-only git work needs backup or restore.
 ---
 
 # Backing Up Git History No Remote Has
@@ -56,6 +56,55 @@
 6. **Report what you excluded**, in a file the owner can read: the exact repository and ref, and
    why. A silent skip is indistinguishable from data loss later.
 
+## Work that is not a commit yet
+
+A bundle carries commits reachable from the refs you name. Staged changes, unstaged edits and
+untracked files are in no bundle, no remote and no `.git` object, so a repository can report zero
+local-only commits and still hold days of unshipped work — the part most likely to be lost and the
+part nobody can re-derive. Cover it in the same backup job, ahead of the snapshot.
+
+- **Enumerate worktrees with `git worktree list --porcelain` per repository, never by scanning
+  repository roots.** A linked worktree can live outside the repository family, under the tool
+  that created it: on this host `~/.codex/worktrees/<window>/<repo>` (Codex keeps them while
+  `worktree-auto-cleanup-enabled` is false), `~/projects/.claude/worktrees/<repo>/<session>` and
+  `~/projects/<repo>-worktrees/<name>`. Those are often the oldest and dirtiest trees, and a scan of
+  repository roots misses them while the run still succeeds. They share the repository's object
+  store, so they are checkouts, not copies.
+- **Size it before reporting it.** Read the two columns of `git status --porcelain` separately
+  (`M ` staged only, ` M` unstaged only, `??` untracked); a staged-only change shows nothing in
+  `git diff`, so measure it with `git diff --cached --stat`. Rule out whitespace and mode churn with
+  `--ignore-all-space --ignore-cr-at-eol`, and weigh the exposure in bytes, not files: untracked
+  build output can outweigh months of source edits.
+- **Archive the files as they are on disk; do not commit, stage or stash.** A file on disk holds
+  its staged plus unstaged content, so one archive covers both. `git stash create` covers tracked
+  changes only and needs a ref to stay reachable. Which work to keep is the owner's judgement.
+- **Write the status listing to a file, never through `$(...)`.** `git status --porcelain
+  --no-renames -z` separates paths with NUL bytes, and command substitution drops them: every path
+  runs together into one line, the archive comes out empty, and the run reports success. Redirect
+  to a file and convert with `tr '\0' '\n'`. `--no-renames` keeps each record one path.
+- **Keep only paths that exist.** A staged deletion has no content, so the archive holds fewer files
+  than `status` counted; state that arithmetic rather than reporting a shortfall.
+- **Record branch and HEAD beside each archive.** Without them a restored pile of files cannot be
+  placed back on anything.
+- **Write the archives inside a directory the backup already snapshots**, so the source list stays
+  unchanged, and prune whole dated run directories by age.
+- **Bound each archive by the store's per-file cap.** A store that skips files above a size still
+  reports success, so one bulk file (a rendered video, a narration WAV) can take a whole worktree's
+  archive out of the backup, source changes included. Read the cap from the store's own policy; see
+  `backup-and-restore-verification`.
+- **Give the step its own last-run record and alarm on it**, not on file mtimes, and count with
+  `wc -l <file` rather than `grep -c … || echo 0` (on zero matches `grep -c` prints `0` and exits
+  non-zero, so the fallback adds a second line).
+- **Verify by extracting one archive into scratch and hashing files against the live tree.** A
+  tarball that opens is not the same claim as files that match.
+
+`references/uncommitted-work-archives.md` has the enumeration, archive, manifest, last-run and
+restore-drill commands. On this host `~/.local/libexec/agent/worktree-snapshots.sh` (source:
+`agentic-workstation-notes/libexec/`) is the deployed producer: it writes into
+`~/.local/state/git-bundles/worktrees/<date>/` with `manifest.tsv` and `last-run.txt`, runs inside
+the backup job before the snapshot, and is read-only against the repositories. Read it before
+changing it rather than writing a second one.
+
 ## Scheduling the rebuild alongside the backup
 
 A backup system snapshots the bundle directory, so the rebuild must be a step in that same
@@ -146,6 +195,9 @@
 - [ ] Every bundle passes `bundle verify` against its own repository
 - [ ] Manifest commit count agrees with what the repository reports for those refs
 - [ ] Every bundle was drilled back, result recorded per bundle — 0 missing by set difference
+- [ ] Every worktree enumerated through `git worktree list`; each dirty one archived with branch
+      and HEAD, its file count reconciled against `status` minus staged deletions, and one archive
+      extracted and hash-compared against the live tree
 - [ ] Excluded refs and repositories named in a file, with the reason
 - [ ] No `tmp_pack_*` residue and no surviving git process
 
--- live/backup-and-restore-verification/SKILL.md
+++ draft/backup-and-restore-verification/SKILL.md
@@ -42,9 +42,18 @@
 
 - A commented-out line or a moved directory drops an item while every run still
   says success, so the count check is the cheap detector for silent shrink.
+- **Cross-check the bytes, not just the counts.** When the job writes derived artifacts
+  before the snapshot (archives, bundles, exports), the bytes their status line reports
+  must reappear as the snapshot's growth. A status saying `bytes=N failed=0` speaks for
+  the writer, not the store; a measured gap is a finding, not rounding. Work it both
+  ways — where did what I added go, and what is on disk in the source but absent from
+  the snapshot. That is how the 405 MB archive in Standing traps was found.
 - Know what is excluded by policy rather than by accident: most tools ship global
-  ignore rules (logs, caches, package directories) that skip real files without
-  mentioning it. Read the policy before telling anyone a file is captured.
+  ignore rules (logs, caches, package directories) and a **per-file size cap** that skip
+  real files without mentioning it. Read the policy before telling anyone a file is captured.
+- **Count what the jobs capture, not what repository roots contain.** Staged and
+  untracked work lives per worktree, so a source list built from repository roots misses
+  it; the procedure is in `git-history-backup` ("Work that is not a commit yet").
 - Changing the source list is the owner's decision, not maintenance. Propose the
   addition with its size and what it protects; do not add it on your own.
 
@@ -115,11 +124,25 @@
 "Optimize Mac Storage" (`defaults read com.apple.bird optimize-storage` = 1 here) means eviction
 can happen without anyone asking, so "it has not happened yet" is not a defence.
 
+**Put the repair in the job, cheap and bounded.** Reuse the pass that already checks whether files
+uploaded and read both states from it, rather than scanning twice — one `fileproviderctl evaluate`
+per store file cost 46–70 s over ~2.3 k files here. `brctl download` only asks, so retry a fixed
+number of times (four passes, 30 s apart, about 2 min worst case) and then back up everything else,
+recording what stayed evicted. Write the field even when it reads 0, and treat a missing field as
+its own finding: a healed run and one that never checked must not look the same.
+
 **Prove readability with an empty cache.** A restore can be served entirely from kopia's local
-cache — 4.7 GB here — and then a broken store looks healthy. Set `KOPIA_CACHE_DIRECTORY` to a
-fresh empty directory and restore one small file from the newest snapshot; compare its hash with
-the source. That is the only drill that involves the off-site bytes at all.
+cache — 4.7 GB here — and then a broken store looks healthy. Point `KOPIA_CACHE_DIRECTORY` at a
+fresh empty directory, restore one small file from the newest snapshot against the **existing**
+config file, and compare its hash with the source. That is the only drill that involves the
+off-site bytes at all. Two details decide whether it means anything:
 
+- **Do not copy the config file to get a clean cache.** The repository password is read from the
+  login Keychain under the original config's identity, so a copy prompts for it and fails without
+  a terminal. The environment variable on the existing config is the whole mechanism.
+- **Confirm the bytes came from the store.** Record the cold cache size before and after; it should
+  grow by roughly the restored file's size. A flat cache means nothing was fetched.
+
 **Prevention is the owner's setting; confirm it by reading it back.** The command line cannot
 stop eviction — `brctl` here has only `download` and `evict`, and `brctl pin` answers "No such
 operation". The setting that does stop it is System Settings → Apple Account → iCloud → iCloud
@@ -133,6 +156,23 @@
 iCloud Drive's shell path is `~/Library/Mobile Documents/com~apple~CloudDocs`; Finder shows it as
 iCloud Drive, and `~/Library` is hidden there, so reach it with ⇧⌘G and a pasted path.
 
+## 8. A silent producer is worse than a failing one
+
+Anything that generates what the backup then snapshots — commit bundles, archives of uncommitted
+trees, exports, derived indexes — can stop running while the backup job keeps exiting 0 over
+yesterday's files. Each producer needs a one-line last-run record of its own (timestamp, counts,
+failures) and a check that treats a bad record as a problem: file missing, line unreadable,
+timestamp past the freshness limit, failure count non-zero.
+
+- **Fail closed on a missing field.** A check that silently accepts an absent field reports health
+  for exactly the producer that stopped reporting it.
+- **Test the check, not only the happy path.** Feed it fresh, stale, failed, missing, empty and
+  garbage records before trusting it. In bash, also prove the counter can move at all: a counter
+  incremented inside `producer | while …` is lost in the subshell, so the line always says
+  `failed=0`; feed the loop with `while … done < <(producer)` and make one item fail once on purpose.
+- **Keep the run going when a producer fails:** count it, write it into the run's record, and
+  snapshot what is there. Aborting trades a stale copy of one item for no copy of anything.
+
 ## Standing traps
 
 - **kopia's `files.maxFileSize` drops a file without saying so, and the snapshot still reports success.**
@@ -151,7 +191,9 @@
   pnpm store read 1.8 GB from `du -sh` (disk blocks) and 1.4 GB from `du -A` (apparent size) at the same
   moment, because it is 166,737 small files. Comparing one tool's figure with another's across two days
   turns a measurement difference into a growth trend — which happened here on 2026-12-15 and was corrected
-  in the retrospective. Read both, or re-read the same tool, before claiming a change.
+  in the retrospective. Read both, or re-read the same tool, before claiming a change. On a directory of a
+  hundred thousand small files, `du` is the measurement to make: a per-file `find -exec stat`
+  over the tree ran past ten minutes and answered nothing the two `du` figures had not.
 
 - **iCloud Drive's `Documents` entry is a symlink to `~/Documents`.** Confirmed 2026-12-14:
   `~/Library/Mobile Documents/com~apple~CloudDocs/Documents` is a symlink to `/Users/<user>/Documents`,
--- live/backup-and-restore-verification/references/kopia-repository.md
+++ draft/backup-and-restore-verification/references/kopia-repository.md
@@ -59,6 +59,19 @@
 because it holds only excluded entries; check with `ls` on the snapshot rather
 than assuming.
 
+## A file larger than `files.maxFileSize` is dropped, silently
+
+```bash
+kopia --config-file="$CFG" policy show --global --json | jq '.files.maxFileSize'
+```
+
+The text rendering rounds it (`Ignore files above: 209.7 MB`); the JSON gives exact bytes
+(`209715200`, 200 MiB). Read the JSON when comparing against a real file, and read it from the
+policy rather than copying the number into a script. The run still reports success and the file
+is simply not in the snapshot. One oversized member takes a whole archive out of the backup, so a
+producer budgets each archive against the cap, smallest files first, and records what it dropped;
+see `SKILL.md` Standing traps and `git-history-backup`.
+
 ## Restore drill
 
 ```bash
--- live/git-history-backup/references/uncommitted-work-archives.md
+++ draft/git-history-backup/references/uncommitted-work-archives.md
@@ -0,0 +1,103 @@
+# Archives for staged and untracked work
+
+A bundle carries commits only. This is the companion capture for everything that is not a commit
+yet, written per worktree and read back per worktree.
+
+## Enumerate every worktree
+
+```bash
+cd "$ROOT" || exit 1
+for gitdir in */.git */*/.git; do
+  [ -d "$gitdir" ] || continue
+  repo="${gitdir%/.git}"
+  git -C "$repo" worktree list --porcelain 2>/dev/null |
+    awk '/^worktree /{print substr($0, 10)}'
+done
+```
+
+`git worktree list` is the only complete answer. A linked worktree can sit anywhere on disk: beside
+the repository as part of a lane convention, under a hidden directory an agent tool owns, or under
+one application's root. A runtime that creates a worktree per parallel session and ships with
+automatic cleanup disabled leaves those trees behind after the session closes, so the oldest dirty
+trees on a host are frequently in an application-managed root rather than in the source tree. Any
+enumerator that walks repository roots alone reports "no dirty work" while those sit there.
+
+Two more things to read per worktree, because the archive is only interpretable with them:
+`git -C "$wt" branch --show-current` (empty on a detached HEAD — record `detached`) and
+`git -C "$wt" rev-parse HEAD`.
+
+## List the paths that exist
+
+```bash
+st="$RUN/$name.status"
+git -C "$wt" status --porcelain --no-renames -z >"$st" 2>/dev/null
+tr '\0' '\n' <"$st" | cut -c4- >"$RUN/$name.list"
+```
+
+- **Redirect, never capture.** `status=$(git status --porcelain -z)` in a shell variable loses every
+  NUL separator, so the whole worktree becomes one path, `tar` archives nothing, and the failure
+  looks like an empty repository rather than a parsing bug.
+- **`--no-renames`.** A rename otherwise occupies two NUL-separated fields, so a positional read
+  pairs the new path of one entry with the status of the next.
+- **`cut -c4-`** drops the two status columns and the space. Do not strip quotes; with `-z` git does
+  not quote paths.
+- **Filter to paths that exist.** A staged deletion has no content, and `tar -T` fails the whole
+  archive when given a missing name. Skip those, and expect the archived count to be smaller than
+  `status` reported.
+
+## Archive, and prove the archive is readable
+
+```bash
+n=$(wc -l <"$present" | tr -d ' ')
+[ "$n" -gt 0 ] || continue
+tar -czf "$RUN/$name.tar.gz" -C "$wt" -T "$present" && tar -tzf "$RUN/$name.tar.gz" >/dev/null
+```
+
+A `tar` that wrote zero bytes still exits 0 when its list is empty, so gate on the count first and
+re-read the archive with `tar -tzf` before recording it. Delete a failing archive and count it as a
+failure: an archive that cannot be listed is a backup that restores nothing.
+
+Put `$RUN` inside a directory the backup job already snapshots. The source list stays unchanged,
+and the nightly job carries the archives without anyone widening the scope.
+
+## Manifest, one row per worktree, one run directory per day
+
+```
+date  repo  worktree  branch  head  files  bytes  archive
+```
+
+The manifest is what a restore reads and what a count in the log is checked against. Record the
+absolute worktree path, not the directory name: two repositories can produce the same worktree
+directory name, and a restore that guesses the parent is a restore to the wrong place.
+
+Prune a whole run directory by age rather than individual files, so a half-written day cannot
+survive as a fragment of itself. Exercise the prune in a sandbox first with dated decoys — a
+directory named for a date is not evidence that its mtime agrees, and `find -mtime` reads mtime.
+
+## Last-run record
+
+```
+<timestamp> worktrees=<n> files=<n> bytes=<n> failed=<n>
+```
+
+A health check reads this line and alarms when it is missing, unreadable, older than the backup
+interval, or reports `failed` above zero. Its absence matters more than its numbers: when the step
+stops running, the snapshot keeps succeeding over the previous day's archives and reports a clean
+backup of work that is no longer being captured.
+
+## Restore drill
+
+1. **Extract every archive and compare against the files still in place.** Sample a few paths per
+   archive, hash both sides, and require zero mismatches. Record the result per archive; "the
+   script exited 0" is not a coverage claim.
+2. **Then restore one archive from the backup repository itself with an empty cache**, so the bytes
+   provably come from the stored copy rather than from a local staging cache. Watch the cache grow
+   by roughly the archive's size as the confirmation.
+3. **Restore to a target name with no archive suffix.** A backup tool that sees `.tar.gz` on the
+   destination writes an archive *around* the bytes instead of the bytes, so the restored file is
+   slightly larger and hashes differently — which reads as corruption in the stored copy. Restore
+   to `x.bin` and compare.
+
+A bucket of archives also needs a stated restore path for a human: extract, then copy the files
+back over the worktree they came from. Say that in the run record, because a directory of dated
+archives is otherwise unreadable to whoever needs it in a hurry.
```
