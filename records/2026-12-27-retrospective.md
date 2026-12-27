# 2026-12-27 deep retrospective and plan

Written 2026-12-27 17:10 CST, after the owner asked 「做完整深度复盘，和后续规划」.
It covers 2026-12-25 21:00 to 2026-12-27 17:07 CST, since the 2026-12-25
retrospective. The state below was read again at 17:07 CST (ledger,
consistency, intent, unit suite, Manager library, queue and leases); evidence
is cited by commit, record or handover entry.

## 1. The goal and where it stands

The goal set on 2026-12-17 stands: one declaration per capability,
materialised natively on each harness, reconciled daily, and each deployed
pair shown to work by a real task. On 12-25 the owner widened it to prefixed
library names and a clean end state. On 12-26 a committee
(`records/2026-12-26-skills-repos-committee.md`) placed `agent-skills` as the
governance repository for the standard, registry, consistency check and
evidence ledger, and `personal-agent-skills` as the byte source and
provenance; the owner then put `agent-skills` under ETHOS (「纳管，然后把下一
批安全修复做了」) with Python 3.14.

What happened in the span:

- 12-25 21:06–22:15: the app auto-update was turned off
  (`auto_update_apply=off`, read back); the 7 `error` packages rechecked;
  `wshobson--evaluation-methodology` updated, its 3 rows rerun and rebound
  (802e353); one `skills-audit/l2_runner.py` for every batch, with the codex
  429 retry and the publisher-prefix match (5a6f116, b12e9f1, 9f9915c).
- 12-26 04:50–06:21: `skills-audit` cleaned under the retention rule
  (204 → 44 MB, 779 `work` folders emptied, 2e8bb11); personal `build/`
  (15 GB) deleted (33e299a); the `claude-skills` fork and its PR closed and
  deleted (0445c6b).
- 12-26 06:18–06:50: committee record (d843d8a); first fixes in personal
  (ca033956).
- 12-26 07:05–13:00: ETHOS adoption of `agent-skills` (50c9bbe, 0b32f38,
  fb32f39, 3180889); root files moved under `governance/`; hooks and the SSH
  trust anchor bound; `dev` branch and candidate checkout; the quality floor
  declared in `.ethos/profile.toml` and `pyproject.toml` (1dfa4d8, a2046bd);
  personal 77 `build/` citations annotated (ac10d9cd) and the inventory
  marked as a dated record (6376f280).
- 12-26 13:21–13:40: external updates of 23 packages; cua-driver and
  ui-ux-pro-max rerun on three harnesses, 6 rows rebound (1a8f53b).
- 12-26 13:40–16:50: the gates readiness found were fixed: 22 files
  formatted, records prose and markdown lint, Ruff on `tools/` and the
  runner, six files split under the 500-line ceiling, `skills-audit/**`
  marked `ethos-role=data`; the 96 archived per-batch scripts and 3 orphaned
  READMEs deleted under the owner's decision (bef2ee2, c62b3b4).
- 12-26 17:10–23:12: seven full-proof tickets: 46300 failed (runner file
  handles, fixed in 21288f2), 56427 passed → 21288f2 landed and closed out;
  publish blocked on `publication_peers_missing` → `.ethos/release.toml`
  (eb08698); 98511 failed (OpenSpec design headings, fixed in 4537167),
  98059 released exit 130 without admission, 667 passed → 4537167 landed and
  published; tasks ticked (a0e3107); `declare-publication-peer` archived
  (d513129); 6821 passed → d513129 landed and published.
- 12-26 23:33: the first lane retired by `lane retire abandon --review-content`
  on the owner's 「退休工作树」.
- 12-27 06:29–07:40: pin ownership documented in personal `AGENTS.md`
  (c8da6f18); 175 orphan lineage directories moved to `provenance/retired/`
  with 17,594 + 13 references rewritten (d1555ccb); the 7 stale paths in
  agent-skills `skills-audit/upstream-path-20261214.tsv` fixed in a lane
  (7b3099f, ticket 51144), landed, published and the lane retired.
- 12-27 15:14–16:36: closeout found 3 `evidence_expired` for
  `hengyangds--agent-swarm` (the library copy changed at 08:12); under
  「重审改账本」 a new batch `skills-audit/l2-20261227-update` ran; codex
  passed on the plain request, claude_code and hermes did not select the
  skill on the plain request and passed when it was named; the ledger was
  rebound (574c2d1, ticket 32349), landed and published, the lane retired;
  personal `SKILL.md` synced to the library copy (a4c2a9ca).

State at 17:07 CST 2026-12-27:

- Library: 226 packages, 1 preset; both auto-update settings `off`.
- Ledger `evals/evidence.json`: 519 rows — 513 `passed`, 6 `pending`,
  0 `failed`; 52 rows carry an explicit (skill-named) result in `evidence`,
  55 notes mention the skill being named; 18 open candidates, all due
  2027-01-17.
- Checks: consistency `--no-updates` new 0, unseen 0, accepted 14;
  `intent.py --evaluate --check` 207 packages evaluated (196 portable,
  11 bound), 207 conform, 83 exceptions; the unit suite runs 115 tests and
  passes.
- `agent-skills`: `dev = candidate/dev = origin/dev = 574c2d1`, clean;
  `origin/main` stays at 3180889; no active OpenSpec change; `ethos status`
  pass/ready, 0 gaps; no own ticket, 0 leases, 0 lease bindings;
  `skills-audit/` is 44 MB in 31 `l2-*` batches; 55 files in `records/`,
  7 in `decisions/`.
- `personal-agent-skills`: `main = origin/main = a4c2a9ca`, clean; its
  `skills/hengyangds--agent-swarm/SKILL.md` is byte-identical to the library
  copy.

## 2. What worked

- The ETHOS lane chain was repeated end to end five times (tickets 56427,
  667, 6821, 51144, 32349): lane commit, readiness, queued full proof,
  attestation, land, closeout, publish receipt, then lane retirement. Each
  published head on `origin/dev` matches the ticket's attestation head.
- Deleting the 96 archived scripts removed the only static-gate blocker
  (2062 findings → 0) and shrank the archive from 204 MB to 44 MB; the unit
  suite stayed at 115 passing tests.
- The ledger binds to the content hash, so the external library change
  surfaced as exactly 3 `evidence_expired` rows for one package, and the
  re-review could be scoped to that package on three harnesses.
- The 12-19 resident pattern held: when the plain request did not select the
  skill, the skill-named rerun was recorded next to it and the row kept its
  note, so the ledger states both facts without loosening the acceptance.
- The provenance move was verified by counts: 175 `git mv` renames, 17,594
  absolute and 13 relative references rewritten across 245 files, zero
  residual old paths, and 25 personal tests passing before the push.
- `queue-ticket.py` printed the START line and its readings, the keeper
  acknowledged each START and DONE, and every ticket's queue, admission and
  release times are on file under
  `~/Library/Application Support/agent-skills-evidence/`.
- The 12-26 cleanup of `skills-audit` followed the retention rule written on
  12-25 without deleting any cited file; the rule's wording was corrected in
  `evals/README.md` at the same time.

## 3. Failures and repeated work, by root cause

1. **The quality floor was declared before the repository met it.** The first
   readiness after adding `.ethos/profile.toml` failed five gates (format,
   markdown lint, prose, static, config) over pre-existing debt: 22 drifted
   files and 2315 Ruff findings. Root cause: adoption went ahead without
   first running the ETHOS gates over the existing tree. Correction: the same
   day's fixes brought all nine readiness gates to pass; the lesson is to run
   the gates before declaring the floor that turns them on.
2. **Two full-proof tickets failed on checks that readiness does not run.**
   Ticket 46300 failed the behavior gate because `l2_runner.py` never closed
   its file handles (unittest did not report it, `pytest -W error` did; fixed
   in 21288f2). Ticket 98511 failed the OpenSpec gate because the new
   `design.md` lacked the template headings (fixed in 4537167). Root cause:
   readiness leaves behavior `not_run` and does not validate a change's
   documents; those checks run only in the full proof. Correction: after the
   first failure the focused `ethos prove --gate static --gate behavior --execute` was run before requeueing; from now on run that and
   `openspec validate` before queueing a full proof.
3. **Ticket 98059 was released with exit 130 and never admitted.** The cause
   was not found; the ticket was queued again as 667 and passed. Correction:
   none yet; read the queue file and helper log first if it recurs.
4. **`ethos land --apply` was called without `--actor` and was refused with
   `lease_holder_mismatch`.** The preview had passed without it. Correction:
   pass `--actor` on every land call, copied from the preview's next action.
5. **Lane retirement was blocked twice by ignored files.** Running Python
   tools inside the lane worktree wrote `tools/__pycache__/*.pyc`, which the
   retirement check counts; the first lane also had untracked material and
   needed `lane retire abandon --review-content` on the owner's word
   「退休工作树」. Correction: run lane-local Python with `-B` or
   `PYTHONDONTWRITEBYTECODE=1`, and check `git status --ignored` before
   retiring a lane.
6. **The library copy changed outside the source repository.** On 12-27
   08:12 the library `SKILL.md` of `hengyangds--agent-swarm` gained a new
   description while `personal-agent-skills` kept the old one until 16:10.
   Who made the edit is unproved; both auto-update settings read `off`. Root
   cause: the library and its source repository can drift while nothing
   couples them. Correction: the consistency check exposed the drift as
   `evidence_expired`; the owner then chose to bring the source repository to
   the library copy. Next time a library content change appears, re-review
   and sync the source copy in the same round.
7. **The narrowed description changed natural triggering.** Under the new
   description (read-only subagent work items) the claude_code and hermes
   plain requests no longer selected the skill; the old L2 case asks for a
   split of four tasks that all edit files, so its acceptance still passed
   without the skill. Root cause: the L2 case was written for the old
   description and no case tests the new claim (a read-only split). Correction:
   add a case that fits the new description before drawing a conclusion about
   the skill's natural triggering.
8. **One push failed and succeeded on retry.** At 16:10 the first
   `git push origin main` in personal failed with "Could not read from remote
   repository" and the retry pushed `d1555ccb..a4c2a9ca`. On 12-26 23:36 an
   `ls-remote` failed to resolve `github.com`. Cause not explored.
9. **A cross-repository pointer went stale.** `notes/skills.md` line 11 still
   names `~/projects/agent-skills/STANDARD.md`, which moved to
   `governance/standard.md` on 12-26 07:43. Root cause: the notes repository
   is read-only to this session and the move did not name its pointer.
   Correction: the owner or the notes session updates the line.
10. **The 12-25 retrospective's plan item on natural triggering stayed open.**
    The follow-up observation of a Claude Code sibling call by bare name was
    never made; it waits for a free window, as before.

## 4. Decisions taken under delegation

- 12-26: moved the two root files under `governance/`, installed hooks, bound
  the SSH trust anchor, created the candidate checkout, and switched the
  main checkout to `dev` (owner: 「纳管」).
- 12-26: deleted the 96 archived per-batch scripts and 3 orphaned READMEs,
  and rewrote the retention wording in `evals/README.md` (owner:
  「删除归档脚本」).
- 12-26: added `.ethos/release.toml` with the GitHub publication peer (owner:
  「加配置并推送」), and archived `trim-stage3-record` and then
  `declare-publication-peer`.
- 12-26 23:33: retired the first lane with `lane retire abandon --review-content` (owner: 「退休工作树」).
- 12-27: settled the 16 pin disagreements as documentation in personal
  `AGENTS.md` (capture revision vs current pin) without changing any pin
  (owner: 「继续 personal-agent-skills 的剩余修复」).
- 12-27: moved 175 orphan directory records to `provenance/retired/` and
  rewrote their references (owner: 「搬到 retired 目录」); fixed the 7 stale
  paths in the agent-skills TSV and left the `/private/tmp` false match
  untouched (owner: 「把 agent-skills 那 2 个旧路径引用也改了」).
- 12-27: for the agent-swarm re-review, reused the old case unchanged, ran
  the skill-named rerun on claude_code and hermes after the plain run missed
  the skill, and kept the rows `passed` with a note (owner: 「重审改账本」).
- 12-27: synced personal `SKILL.md` byte-identically to the library copy
  (owner: 「把 personal-agent-skills 的 agent-swarm 同步成新描述」).
- 12-27: removed the ignored `tools/__pycache__` from the lane before
  retirement, as disposable bytecode.

## 5. Ranked risks

1. A library edit can come from outside the source repository (12-27 08:12,
   source unproved) and is noticed only at the next consistency check.
   Owner: the owner for the source question, this session for the follow-up
   sync.
2. Natural triggering is unproved for the 52 rows that carry a skill-named
   result, and the narrowed agent-swarm description adds a second case where
   it was not observed. The owner has declined description edits before.
   Owner: this session to measure; the owner if a description change is
   proposed.
3. `origin/main` of `agent-skills` stays at 3180889 while `dev` is the
   published mainline at 574c2d1; any reader or note that follows `main` sees
   the pre-ETHOS content. Owner: the owner to decide whether `main` is
   retired or re-pointed.
4. Six `pending` rows wait unchanged on host conditions: Hermes approval
   guard (`constraint-driven-development`), Codex signed-commit sandbox
   (`git-workflow-and-versioning`) and screen capture (`screenshot`), and the
   HeyGen sign-in (`style-sampling` ×3). Owner: the owner for the host
   setup; this session for the reruns.
5. The 18 open candidates are due 2027-01-17 and nothing reads them before
   then.
6. A queued full-proof ticket can be released before admission (98059,
   exit 130) and nothing retries it; the fix is a manual requeue.
7. The retirement check counts ignored files, so lane worktrees can be
   blocked late; the `abandon --review-content` path can dispose of untracked
   content and needs the owner's word each time.
8. `skills-audit/` keeps 31 batches (44 MB); the retention rule now exists
   and was applied once, but no step runs it again on a schedule.

## 6. Open for the owner

- Who or what edited the library copy of `hengyangds--agent-swarm` at 12-27
  08:12; both auto-update settings already read `off`.
- Whether `origin/main` of `agent-skills` is retired or re-pointed to `dev`.
- `notes/skills.md` line 11 still names the moved `STANDARD.md`; the notes
  repository is read-only to this session, so the line needs the owner or the
  notes session.

## 7. Unproved

- The source of the 12-27 08:12 library edit.
- The cause of ticket 98059's exit 130 before admission.
- The cause of the two transient GitHub connection failures (12-26 23:36 and
  12-27 16:10).
- Whether a Claude Code run selects the narrowed agent-swarm skill on a task
  that fits it (read-only split); only the old, mutating case was run.
- Whether any reader still follows the stale `notes/skills.md` pointer.

## 8. Plan

1. Owner: name the source of the 12-27 08:12 library edit; if unexpected,
   decide to keep or revert the description. Both auto-update settings are
   `off` as of 17:07.
2. This session, next: write an L2 case for `hengyangds--agent-swarm` that
   fits the new description (two or more independent read-only inspections)
   and run it on the three harnesses; add the result to the ledger row so the
   narrowed claim is measured.
3. This session, from now on: before queueing a full proof, run the focused
   `ethos prove --gate static --gate behavior --execute` and
   `openspec validate`; run lane-local Python with `-B`; check
   `git status --ignored` before retiring a lane.
4. Owner or notes session: point `notes/skills.md` line 11 at
   `~/projects/agent-skills/governance/standard.md`.
5. This session: when a library content change appears as `evidence_expired`,
   re-review it and sync the `personal-agent-skills` copy in the same round.
6. Owner: decide whether `origin/main` of `agent-skills` is retired or
   re-pointed.
7. 2027-01-17: review the 18 candidates.
8. This session: on the next ticket queued, if 98059's exit 130 recurs, read
   the queue file and the helper log first.
