# 2026-12-30 deep retrospective and plan

Written 2026-12-30 10:00 CST, at the first boundary after the date changed.
It covers 2026-12-29 12:00 to 2026-12-30 10:00 CST, since the 2026-12-29
retrospective. The state below was read again at 09:55–10:05 CST (git refs,
ledger, consistency check, `skills-audit/` inventory); evidence is cited by
commit, record, ticket or handover entry.

## 1. The goal and where it stands

The goal stands: one declaration per capability, materialised natively on
each harness, reconciled daily, and each deployed package and harness
judged on the library's current content.

The afternoon and evening of 2026-12-29 closed the gaps the 12:05
retrospective listed:

- The L2 acceptance rule changed at its owner: a case asserts completeness
  by content (`contains`, `xml_contains`, or `runs` of the skill's own
  validator); `min_bytes` is only an anti-empty guard and does not exceed
  the smallest template the skill ships. A unit test checks every committed
  case of a batch dated 2026-12-29 or later. Landed as `ff042a6`.
- The 11:47 external update round was re-reviewed: 8 packages, 21 rows, all
  passed under the new rule; `diagram-design`/codex passed with the
  rewritten case. Landed as `97e877e`.
- `tt-a1i--archify` was updated to upstream `4e9bcf34` after the owner
  confirmed removing 7 old paths whose 14 files were byte-identical to the
  old upstream `61a8366a`; its 3 rows were rerun and passed. Landed as
  `b6b511a`.
- `hengyangds--data-department-work` was pinned at `v11.2.0`
  (`983a4a69…`); its 3 rows were rerun at content `669b2560867e` and passed.
  Landed as `a6faf1a`.

State at 09:55–10:05 CST: `dev` and `origin/dev` at `a6faf1a`; ledger 519
rows (513 passed, 6 pending, 0 failed); consistency check new 0, accepted
14, unseen 0; 18 candidates due 2027-01-17; `skills-audit/` 61 MB in 36
`l2-*` batches before this change's cleanup. On 2026-12-30 the owner said
「快进，然后清 skills-audit」: `origin/main` was fast-forwarded from
`3180889` to `a6faf1a` (it was an ancestor, 48 commits behind), and this
change runs the retention pass.

## 2. What worked

- Fixing the acceptance rule at its owner, with a unit test over committed
  cases, settled `diagram-design`/codex without editing the skill or the
  failed 12-28 batch.
- The re-review under the new rule reused the 12-25 cases unchanged for
  7 packages and rewrote only the two whose cases judged by size alone.
- Before removing archify's held-back paths, the 14 files were compared
  byte for byte with the old upstream tree; the owner then confirmed.
- `ethos lane refresh-base` moved the ddwg lane onto the moved main without
  a new lane.
- Archiving before retiring the lane worked for both changes; no stranded
  Change this period.

## 3. Failures and repeated work, by root cause

1. **A size-only criterion judged completeness.** `diagram-design`/codex
   wrote a 4.1–4.6 KB flowchart that ran the skill's own `self_check.py`
   clean but fell under the 5,000-byte floor. Root cause: the case measured
   size, not content. Fixed in `evals/README.md`, `l2_runner.py` and
   `tools/test_l2_runner.py` (`ff042a6`).
2. **A new environment-variable name was refused by the format gate**
   (`product_reference_not_admitted_at_baseline`). Fixed by using a module
   constant `LIBRARY_ROOT` instead of an env var.
3. **`self_check.py --offline` failed on template Google Fonts.** The skill's
   own step 5 runs the checker without `--offline`; the `runs` entry follows
   the skill.
4. **Readiness blocked on untracked Ruff-failing `.py` run outputs** under
   a batch's `work/` folder. Removed the two files; they were agent outputs,
   not case inputs.
5. **Rule 9 refused one queue** (pressure level 2 at 15:17:58); re-queued
   after pressure returned to 1. The helper behaved as declared.
6. **`ddwg` remote is named `github`, not `origin`**, and its lane was
   started before archify landed; handled with `git ls-remote --tags github`
   and `refresh-base`.

## 4. Decisions taken under delegation

- Rewrote the `diagram-design` and `planning-with-files` cases under the
  2026-12-29 rule; `runs` uses `sh` with `find … -exec python3
scripts/self_check.py {} +` in the skill directory.
- Kept the 12-28 `l2-20261228-update` batch and its failed row as recorded;
  the new batch is `l2-20261229-update`.
- In this retention pass, left the `attempts/` folders of
  `l2-20261221-appupdate3` and `l2-20261221-hindsight` untouched: they are
  not in `runs/` layout, records cite them, and per-run logs sit inside
  their `work/` folders.

## 5. Ranked risks

1. Six `pending` rows wait on host conditions: 3 `style-sampling` rows need
   a HeyGen sign-in (owner), 3 others hit sandbox limits (hermes approval
   guard, codex signed commits, codex screenshot sandbox).
2. The 18 open candidates are due 2027-01-17 and nothing reads them before
   then.
3. Natural triggering is unproved for the 56 rows that carry a skill-named
   result; the owner has declined description edits.
4. The retention pass has no schedule; `skills-audit/` grows with each
   update round until a retrospective runs it again.
5. Three 2026-12-29 batches were created after the 12-05 retrospective and
   were reviewed only in this record.

## 6. Open for the owner

- HeyGen sign-in for the 3 `style-sampling` rows, if they should be run.
- The 18 candidates, on 2027-01-17.

## 7. Unproved

- Natural triggering for the 56 skill-named rows.
- The cause of the transient publish push failure on 12-28 (carried).

## 8. Plan

1. This change: empty the `work/` folders of the eight reviewed batches
   (2026-12-29 retention pass).
2. 2027-01-17: review the 18 candidates.
3. Ongoing: after each external update round, run the consistency check,
   rerun the L2 rows of changed packages under the 2026-12-29 rule and
   rebind them; after an ETHOS release, move the pins.
