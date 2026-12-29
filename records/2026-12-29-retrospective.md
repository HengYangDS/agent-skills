# 2026-12-29 deep retrospective and plan

Written 2026-12-29 12:05 CST, after the owner asked 「做完整深度复盘，并给出后续规划」.
It covers 2026-12-27 17:07 to 2026-12-29 12:00 CST, since the 2026-12-27
retrospective. The state below was read again at 12:00–12:02 CST (ledger,
consistency, intent, unit suite, Manager library, queue and leases); evidence
is cited by commit, record, ticket or handover entry.

## 1. The goal and where it stands

The goal set on 2026-12-17 stands: one declaration per capability,
materialised natively on each harness, reconciled daily, and each deployed
pair shown to work by a real task. On 12-28 the owner added the upstream
updates of the 41 checked skills and the ddwg pin update, and had the
forge-protection observation sent to ETHOS.

What happened in the span:

- 12-27 17:18–17:42: the 12-27 retrospective committed and published
  (2649322, ticket 56765).
- 12-27 17:48–19:30: the read-only split L2 case for `hengyangds--agent-swarm`
  and the derived-measures design rule landed (42b13f4, 7b4261f, 0a465b4,
  9c12e68); ticket 20673 failed because `openspec/config.yaml` lacked
  `rules.design` after the 0.3.0-beta.2 pin, the owner chose 「我先修再排」,
  and tickets 30176 and 58268 passed (handover 161).
- 12-27 21:25: Symphron constraint C-49 recorded; `branch-role-inventory.py`
  and its tests written; the notes session asked to adopt the script
  (handover 162).
- 12-28 10:43–12:32: GitLab support in the inventory script landed by the
  notes session (880d940, 42287bc); dmgr `forgeRepository` corrected; the
  full inventory reported 12 findings; the Python 3.9 compatibility code in
  `agent-skills` was removed (`drop-python39-compat`: 4ddcfa5 ticket 65305,
  6878866 ticket 51556; handover 163).
- 12-28 13:18–18:13: the inventories were rerun (10 findings: 5 private
  repositories without branch protection); ddwg `main` pushed (383e72d3),
  default branch set to `main`, ruleset 30681125 created; agent-rules
  branches pushed by its own session (6b32c454); the follow-up plan given
  and the forge-protection observation sent to ETHOS (owner 「同意发」).
- 12-28 19:18–22:30: the 41 upstream updates in batches: 36 packages
  refreshed, 3 `source_gone` kept and `tt-a1i--archify` kept on
  `held_back_removals` (owner 「都先保留」); NousResearch retries after
  timeouts and transient git errors.
- 12-28 23:30–12-29 00:45: the L2 rerun of the 12 packages whose content
  changed (31 rows): 30 passed, 1 failed (`diagram-design` / codex); the
  ledger was rebound (f2bc78c, 08d28c9; tickets 39757 and 30249; handover
  164).
- 12-29 07:39–08:30: the `hengyangds--data-department-work` pin moved to the
  rebuilt `v11.0.0` commit 362082c0 after the library copy was updated
  (`chore(intent)` dce7c24, archive 0ae9a3e; tickets 66209 failed, 11317
  passed, 15981 passed; handover 165).
- 12-29 11:47–12:00: another actor ran library updates: `diagram-design`,
  `media-use`, `remotion-to-hyperframes` and `risk-register` changed content
  and more packages were in progress; the consistency check reported 9 new
  `evidence_expired` rows at 11:55.

State at 12:00 CST 2026-12-29:

- Library: 226 packages (up_to_date 197, update_available 17, updating 2,
  error 7, source_gone 3), 1 preset; both auto-update settings `off`.
- Ledger `evals/evidence.json`: 519 rows — 512 `passed`, 6 `pending`,
  1 `failed` (`cathrynlavery--diagram-design` / codex); 56 rows carry an
  explicit (skill-named) result in `evidence`; 18 open candidates, all due
  2027-01-17.
- Checks: consistency `--no-updates` new 9 (the three packages whose library
  content changed at 11:47–11:49 CST, 3 harnesses each), accepted 14,
  unseen 0; `intent.py --evaluate --check` 207 packages evaluated, 207
  conform, 83 exceptions, missing and unexpected empty; the unit suite runs
  114 tests and passes (one test removed with the 3.9 shim).
- `agent-skills`: `dev = candidate/dev = origin/dev = 0ae9a3e`, clean;
  `origin/main` stays at 3180889; no active OpenSpec change; `ethos status`
  pass/ready, 0 gaps; queue holds 1 ticket of another session; 0 leases, 0
  lease bindings; `skills-audit/` is 55 MB in 33 `l2-*` batches; 57 files in
  `records/`, 7 in `decisions/`.
- `personal-agent-skills`: `main = origin/main = a4c2a9ca`, clean.

## 2. What worked

- The ETHOS lane chain ran end to end seven times in the span (tickets
  30176, 58268, 65305, 51556, 39757, 30249, 11317, 15981, with the 12-27
  retrospective's 56765): commit, readiness, queued full proof, attestation,
  land, closeout, publish receipt, archive, then lane retirement. Every
  published head on `origin/dev` matches its ticket's attestation head.
- The ledger rebind was scoped by content hash: 12 packages had changed
  content, 31 rows expired, and the rerun touched exactly those rows.
- The 12-19 resident pattern held: when the plain request did not select the
  skill (5 rows), the skill-named rerun was recorded next to it and the row
  kept a note.
- The pin fix was grounded in content: the skill directory is identical
  between the old and new `v11.0.0` commits, so the content hash stayed
  `5a2e98e4` and no ledger row needed re-review.
- `queue-ticket.py` printed each START line and the keeper acknowledged every
  START and DONE; ticket times are on file under
  `~/Library/Application Support/agent-skills-evidence/`.
- Removing the 8 fixture input `.py` files from the L2 batch commit let the
  static gate pass without touching the cases: they are reproduced by
  `cases.json` setup and files.

## 3. Failures and repeated work, by root cause

1. **A Change is required for every tracked path, and the prewrite gate
   checks template headings `openspec validate` does not.** Prewrite of
   `governance/intent.toml` was blocked by `openspec_material_path_uncovered`
   (`.ethos/profile.toml` sets `material_paths = ["**"]`), so the pin change
   needed a Change; then prewrite blocked on the missing proposal headings
   (`Capabilities`, `New Capabilities`, `Modified Capabilities`, `Impact`)
   and design `Risks / Trade-offs`. Root cause: the headings were not copied
   from the template before validating; `openspec validate` passed without
   them. Correction: copy the template headings from the last archived
   Change before running prewrite.
2. **A commit subject used an undeclared type.** Ticket 66209 failed with
   `commit_subject_invalid` for `governance(intent): …`; the declared grammar
   is `^(build|chore|ci|docs|feat|fix|perf|refactor|revert|style|test)`. Root
   cause: the type was guessed instead of read from `ethos status --json`
   (`commit_policy_enforcement.declaration.subject_pattern`). Correction: read
   the pattern from `ethos status` before writing a subject; amended to
   `chore(intent): …`.
3. **The lane was retired before its Change was archived.** After the pin
   lane was retired, `openspec list` still showed `pin-ddwg-v11` active and
   `archive-change` in the main checkout refused with
   `archive_requires_work_lane`. A new lane
   (`work/20261229-archive-pin-ddwg-v11`) was started just to archive the
   Change, costing an extra proof ticket (15981). Root cause: the Change's
   `tasks.md` workflow line named only landing and retirement, not the
   archive. Correction: the workflow line now names archive, the archive
   head proof, landing, and retirement; archive before retiring.
4. **The static gate flagged fixture Python files in the L2 batch.** Readiness
   on the first L2 commit (8ada0e2) failed on `F821` in archify-pr's
   `api.py` / `billing.py` and `I001` in improve-codebase-architecture's
   `handlers.py` / `http.py` — all inputs from `cases.json` setup or files,
   not agent output. Root cause: the gate runs Ruff over every tracked
   `.py`, including `skills-audit/**/work/`; the 12-25 batch passed before
   the 0.3.0-beta.3 gate. Correction: removed the 8 files from the commit
   (they are reproducible from `cases.json`); the gate passed.
5. **`diagram-design` / codex failed the L2 acceptance twice.** Both runs
   loaded the skill and wrote a complete self-contained HTML flowchart, but
   of 4.6 KB and 4.1 KB, below the case's 5,000-byte minimum (claude_code
   10.7 KB and hermes 9.7 KB passed). Root cause unproved: the updated
   skill's output is smaller, or the threshold (set on 12-25) no longer fits.
   Correction: the row is `failed` with the reason; the owner decides.
6. **`cua-driver` / codex first run hit the daemon not running.** It reported
   the exact error in 33 bytes, below the 40-byte minimum. A rerun with
   `cua-driver serve` started temporarily passed (614 bytes) and the daemon
   was stopped afterwards. Root cause: host state, not the skill.
7. **One publish push failed and succeeded on retry.** Publishing 08d28c9's
   predecessor (f2bc78c) returned `publication_push_failed:github:origin`
   once; the same receipt applied on retry published. Same class as the
   12-27 16:10 failure; cause not explored.
8. **The upstream update batch was slow and flaky.** NousResearch's
   repository took 72 s per `ls-remote`; `skills update` hit 300 s and 600 s
   timeouts, `object not found` and `Connection reset by peer`, and needed
   retries (four rounds for the 21 packages, 19:18–22:30 CST). Root cause:
   upstream repository size and network.
9. **Another actor's update round is creating expired evidence.** At
   11:47–12:00 CST the Manager library was updated by another process
   (audit log `update` rows with no actor); 4 packages changed content,
   7 rows are in `error` (`Skill changed while preparing the update`), 2 are
   `updating` and 17 are `update_available`. Root cause: concurrent work
   without coordination; correction: re-review after the round ends.
10. **A Prettier edge in the lane formatter.** Wrapping a continuation
    inside an inline code span made `ethos lane format` de-indent the line
    non-idempotently (12-28, drop-python39 lane). Correction: keep code
    spans on one line.

## 4. Decisions taken under delegation

- 12-28: updated 36 skills to their upstream head without checking the 24 h
  release age (owner: 「把 41 个技能上游更新分批做」); kept the 3
  `source_gone` and `tt-a1i--archify` unchanged (owner: 「都先保留」).
- 12-28: for the L2 rerun, reused the latest cases, ran claude_code rows as
  subagents, reran 5 rows with the skill named, reran cua-driver/codex with
  the daemon started temporarily, and recorded `diagram-design` / codex as
  `failed` with its reason.
- 12-28: removed the 8 fixture input `.py` files from the L2 batch commit
  and amended it.
- 12-29: updated the library copy of `hengyangds--data-department-work` to
  the rebuilt `v11.0.0` commit before moving the pin (owner: 「改 pin」);
  amended the commit subject; started a second lane to archive the Change.

## 5. Ranked risks

1. A library update round from another actor is running at 11:47–12:00 CST
   and has left 9 `evidence_expired` rows and 7 `error` rows; until it ends
   and the affected packages are re-reviewed, the ledger no longer matches
   the library. Owner: the owner or that session for the round; this session
   for the re-review.
2. `diagram-design` / codex is `failed`; the case's 5,000-byte floor and the
   updated skill's codex output (4.1–4.6 KB) disagree. Owner: decide whether
   to adjust the case or keep the row failed.
3. Six `pending` rows wait on host conditions (unchanged since 12-18).
4. The 18 open candidates are due 2027-01-17 and nothing reads them before
   then.
5. `origin/main` of `agent-skills` stays at 3180889 (pre-ETHOS) while `dev`
   is the published mainline at 0ae9a3e.
6. Natural triggering is unproved for the 56 rows that carry a skill-named
   result; the owner has declined description edits before.
7. Retiring a lane before archiving its Change strands the Change and costs
   a new lane and proof ticket.
8. `skills-audit/` grew from 44 MB to 55 MB (33 batches); the retention rule
   exists and was applied once, but nothing runs it on a schedule.
9. `notes/skills.md` line 11 still names the moved `STANDARD.md`.

## 6. Open for the owner

- `diagram-design` / codex: keep the `failed` row, or adjust the case's
  byte floor for the updated skill?
- Whether `origin/main` of `agent-skills` is retired or re-pointed to `dev`
  (carried from 12-27).
- `notes/skills.md` line 11 still names the moved `STANDARD.md`; the notes
  repository is read-only to this session.
- Who or what ran the 11:47–12:00 library update round (so its result is
  re-reviewed with its owner).

## 7. Unproved

- Who or what ran the 11:47–12:00 library update round (audit log has no
  actor).
- Whether the `diagram-design` / codex outputs meet the skill's intent
  despite the byte floor.
- The cause of the transient publish push failure.
- The cause of the 12-27 16:10 GitHub connection failures (carried).

## 8. Plan

1. This session: after the 11:47 update round ends, rerun the consistency
   check and re-review the packages whose content changed (diagram-design,
   remotion-to-hyperframes, risk-register; media-use has no ledger rows),
   in the same round; retry the `error` rows of the round.
2. Owner: decide the `diagram-design` / codex row.
3. This session, from now on: read the commit subject pattern from
   `ethos status`; copy the OpenSpec template headings before prewrite;
   include the archive in each Change's workflow line and archive before
   retiring the lane.
4. Owner: decide `origin/main`; owner or notes session: fix the
   `notes/skills.md` pointer.
5. 2027-01-17: review the 18 candidates.
6. This session: consider running the `skills-audit` retention rule again
   (55 MB, 33 batches).
