# 2026-12-25 retrospective and plan

Written 2026-12-25 20:55 CST, after the owner asked for a full deep retrospective
and a plan for what comes next (「做完整深度复盘，并给出后续规划」). Every state
below was read again at 20:53–20:56 CST (ledger, Manager database, intent and
consistency checks, archive size); evidence is cited by record.

## 1. The goal and where it stands

The goal set on 2026-12-17 stands: one declaration per capability, materialised
natively on each harness, reconciled daily, and each deployed pair shown to
work by a real task. On 2026-12-25 the owner widened it: 「采用最范式一致，干净、
完整、彻底的方式」「不抱残守缺，追求理想终态」 — the library's identity should be
clean and collision-proof, not patched case by case.

What happened on 12-25:

- 10:02–10:18: catch-up update of `answer-me-with-html` and `cua-driver` (the
  12-24 23:24 instruction fired before the session ended); 6 L2 rows rerun and
  passed (`records/2026-12-25-update.md`, commit fe63f31).
- 16:27–16:35: the Skills Manager app auto-updated 7 packages and failed on 7
  others (`promptfoo` four, `wshobson` three); 18 ledger rows rebound, 5
  packages rerun (15 rows passed), `style-sampling` rebound without rerun
  (blocked by the HeyGen Free plan), commit 1547748.
- 16:59: a claude_code subagent's `rm -rf .playwright-mcp` ran in the home
  directory and deleted `~/.playwright-mcp/`; the owner accepted the
  recommendation not to attempt recovery (20:27).
- 16:28: `wayfinder` installed (skills.sh) and re-sourced to the official git
  repository (16:37, content hash unchanged); no ledger rows, no L2 case until
  20:44.
- 17:56–19:03: the owner chose author-prefixed library names (option 3), asked
  for an expert committee, then corrected the separator from `-` to `--`
  (`records/2026-12-25-skills-committee.md`, commit b88bc58;
  `decisions/2026-12-25-namespace-prefix-identity.md`). All 226 packages were
  renamed in the stopped library (221 changed, 5 kept), with directory, links,
  Manager rows, meta JSON, ledger, intent keys, consistency config and map
  (`records/2026-12-25-library-name-map.json`) moved together, commit eec87f0.
- 19:30–19:55: the source repository `personal-agent-skills` renamed 224
  provenance directories, the 31 live `skills/` directories, 224 lineage
  `package` fields and path references (commit c376813e, pushed); the Manager
  bindings of the 31 packages were repointed and the 25 git rows refreshed to
  the new HEAD (commit 627f64e).
- 20:26: the owner said 「hengyangds 的 skills 应该避免循环加前缀的情况」; the
  consistency check now reports `doubled_prefix` (commit 0bf7308).
- 20:20–20:44: `wayfinder`'s L2 case written and run on all three harnesses
  (all passed); 3 ledger rows added (commit 0d8cedf).

State at 20:54 CST 2026-12-25:

- Library: 226 packages (217 git, 9 local), 519 targets `ok`; names unique,
  no `doubled_prefix`, every name = directory = link basename; 218
  `up_to_date`, 1 `local_only`, 7 `update_status='error'` (4 `promptfoo`:
  connection reset by peer; 3 `wshobson`: repository busy / network).
- Intent: 207 packages evaluated, 207 conform, 0 missing, 0 unexpected, 0
  unmanaged, 0 unused exceptions; 83 exceptions and 40 pins.
- Ledger: 519 rows, 513 `passed`, 6 `pending`, 0 `failed`; 18 open
  candidates, all due 2027-01-17.
- Checks: consistency `--no-updates` 「新问题 0，已接受 14」; unit tests 104
  pass; `intent.py --evaluate --check` exits 0.
- Archive: `skills-audit/` 204 MB in 140 entries.
- Due next: `wshobson--evaluation-methodology` eligible 22:01:30 CST 12-25 (its
  row is in `update_status='error'` after the app's failed attempt); the
  scheduled wait is set.

## 2. What worked

- The committee's separation of identity (source: repo URL + subpath, or source
  directory) from display name (publisher prefix) made the rename mechanical
  and reversible: the map file drives the reverse.
- Editing the stopped library instead of remove + reinstall kept every id, tag,
  preset and deployment; 519 targets stayed `ok` and the content hashes did
  not change.
- The ledger is bound to content hash, not source revision: the rename and the
  `personal-agent-skills` path commit did not void any row; the one hash change
  (`hengyangds--codex-thread-messaging`, `ab9679dd` → `2e9b178c`) was proven a
  zero-line git diff and handled as such rather than rerun blindly.
- The checks caught each real defect: the Hermes `native_missing` for a
  directory-listed skill (fixed by matching `rel` too, with a regression
  test); the broken grok/pi links (retargeted); the doubled-prefix rule made
  a check.
- Small pilots before bulk: three packages first, then batches; every stage
  re-read its evidence (226 names unique, 519 links resolve, meta JSON
  matches).
- The wayfinder L2 case was written to the skill's own contract (HITL,
  `disable-model-invocation`) and the runs showed the three harnesses produce
  the map and stop at charting; Hermes's `skill_view` for `grilling` and
  `domain-modeling` resolved by bare frontmatter name after the rename.

## 3. Failures and repeated work, by root cause

1. **The separator was chosen without asking how the owner reads it.** At
   18:44 the owner picked option 1 (prefix the library name) but the separator
   was mine to choose; I used a single `-`. At 19:00 the owner rejected it
   (「无法区分前缀和后缀」) and at 19:03 「为啥非得是 --」. Everything was
   renamed twice. Root cause: a naming decision the owner will read daily was
   settled by internal convenience without showing a sample name. Correction:
   the committee/pilot pattern — show two or three real sample names before
   bulk; the character-set reason for `--` is now recorded in the rule.
2. **A rename left the source repository inconsistent with the Manager for
   ~40 minutes.** The Manager bindings pointed at `skills/<old>` after the new
   names while the repository still had old directories; one update was run
   before the source rename, one timed out. Root cause: step 4 of the migration
   decision named `personal-agent-skills` as "with that repository's session"
   but no session owned it; I asked only at 19:30. Correction: for a
   cross-repository step, ask its owner first or get the owner's go-ahead
   before touching the other repository (the owner said 「你来处理」).
3. **`hengyangds--codex-thread-messaging` stuck in `updating`.** A 120 s CLI
   timeout killed the process mid-update and left `update_status='updating'`
   and a lock file with a dead pid; the retry printed nothing. Root cause: the
   timeout was shorter than a cold update; the CLI has no stale-lock recovery.
   Correction: check the lock's pid is dead, verify the library copy equals the
   source byte for byte, remove the stale lock, retry; a second stale lock
   (20:05) had the same signature.
4. **Wayfinder was deployed for 4 hours with no ledger row and no case.** It
   was installed at 16:28 outside this session and the daily check reported
   `evidence_missing`; it was closed at 20:44. Root cause: an install made by
   another session or by `skills.sh` does not enter the ledger. Correction:
   any deployed package without rows goes into the next L2 batch.
5. **The app's auto-update bypasses the 24-hour release age** (repeated from
   12-18, 12-20, 12-21; again 12-25 16:31: 7 packages, 18 rows rebound). Open
   owner decision since 12-18; this session cannot turn the app's auto-update
   off without the owner's choice. When the app fails a package (7 today), it
   leaves `update_status='error'`; those rows stay until a manual retry.
6. **The subagent deletion incident (16:59)** — a relative-path `rm -rf` in the
   home directory. Root cause: the task text did not forbid relative deletes.
   Correction: every subagent brief now requires printing `pwd` and using
   absolute paths under the work directory before `rm`, `mv` or cleanup.
7. **The 12-21 program retrospective's plan items that did not happen**: the
   runner still has no codex 429 retry; the archive has no retention rule;
   natural triggering remains unproved for named passes. These stayed open
   because every day since was consumed by updates and reruns.

## 4. Decisions taken under delegation

- 12-25 10:02: updated two packages before the 24-hour age on the owner's
  12-24 instruction; recorded.
- 12-25 16:37: `wayfinder` re-sourced to the official repository, content
  unchanged.
- 12-25 18:44–19:25: the rename was executed by editing the stopped library
  under a backup, because `skills remove` + `install` would lose ids and fetch
  the remote HEAD; the choice of `--` (the only in-set separator) and the
  publisher table (`hengyangds`, `calesthio`, `morluto`) are in the naming
  decision.
- 12-25 19:30–19:55: renamed `personal-agent-skills` provenance and skills on
  the owner's 「你来处理」; committed and pushed.
- 12-25 20:26: the doubled-prefix rule as a consistency finding.
- 12-25 20:20–20:44: the wayfinder case accepts a map written to disk on all
  three harnesses given the skill by name (the skill is HITL and
  `disable-model-invocation`).

## 5. Ranked risks

1. The Manager app still updates the library on its own outside the 24-hour
   age; each launch reopens passed rows (18 rows today). Owner: the owner
   (executor decision open since 12-18).
2. Seven packages sit in `update_status='error'`: the four `promptfoo`
   packages (connection reset; their passed rows are bound to their current
   hashes; `promptfoo-redteam-setup` has two rows, claude_code and hermes) and
   the three `wshobson` packages (network). `evaluation-methodology` is due at
   22:01:30 CST and its three passed rows are bound to the old content hash;
   `wshobson--stride-analysis-patterns` and `wshobson--threat-mitigation-mapping`
   have no ledger rows (not deployed). Nothing is lost yet, but no retry
   runs on its own. Owner: this session.
3. Bare-name sibling calls after the prefix rename: Hermes resolved `grilling`
   and `domain-modeling` from wayfinder's run; Codex looked up the skills
   directories; Claude Code was not observed calling a sibling by bare name.
   Owner: this session, one observation in a real task.
4. Natural triggering is still unproved for the passed rows that needed the
   skill named (e.g. wayfinder on all three harnesses — by design HITL); the
   ledger notes record it; no change of policy (owner declined description
   edits).
5. Checks are content patterns; today's wayfinder accept checks the map's five
   sections but not ticket quality; the claude_code tickets have `Type:` but no
   `wayfinder:<type>` label line and still pass. Owner: this session.
6. Archive `skills-audit/` 204 MB in 140 entries keeps growing; no retention
   rule.
7. 18 open candidates are due 2027-01-17; nothing reads them before then.
8. Six pending rows wait on host conditions (HeyGen Pro ×3, hermes approval
   guard, codex sandbox `.git` write and screen capture); unchanged.

## 6. Open for the owner

- Whether the app's own auto-updates follow the 24-hour release age or stay
  outside it (open since 12-18; the only owner decision still pending).

## 7. Unproved

- Claude Code's bare-name sibling calls after the rename.
- The 7 `update_status='error'` packages' upstream state beyond their last
  error (network for `promptfoo`, GitHub for `wshobson`).
- Whether the app, on its next launch, updates `evaluation-methodology` itself
  before this session does at 22:01.
- That no other session's copy of the library paths (runner `ALIAS`/`DIRS`
  maps in archived runners) is still used live.

## 8. Plan

1. This session, 22:01:30 CST today: re-check the upstream folder commit for
   `wshobson--evaluation-methodology`; update it through the CLI; rebind its 3
   ledger rows; rerun its L2 on three harnesses; record and commit.
2. This session, next: retry the 6 other `error` packages with `skills check`
   one at a time; for those that update, rebind/rerun their rows per the
   release-age rule; leave network failures recorded.
3. This session: when the app auto-updates again, handle it the same day as
   on 12-25 (rebind, rerun the affected rows).
4. This session, at the next free window: one real task observation of a
   Claude Code sibling call by bare name (`wayfinder` → `grilling`); record in
   the wayfinder row's note.
5. This session, at the next retrospective: decide an archive retention rule
   for `skills-audit/` (keep results/logs, review work outputs), fold the
   runner's per-batch `run.py` copies into one package-level runner, and add
   the codex 429 retry.
6. Owner: the app auto-update decision when they want to settle it.
7. Later, 2027-01-17: review the 18 candidates.
