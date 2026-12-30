# Design: 2026-12-30 retrospective and skills-audit work cleanup

## Context

The retention rule in `evals/README.md` lets a retrospective-reviewed batch
lose its `work/` folders; the 2026-12-26 cleanup applied it to 27 batches
and kept `l2-20261225-evaluation-methodology` for the next retrospective.
The 2026-12-29 retrospective (written 12:05 CST) covered up to 12:00 and
listed the retention pass as a follow-up. Since then three batches were
added on 2026-12-29 afternoon and evening.

## Goals / Non-Goals

**Goals:**

- Write the daily retrospective for the period since the last one, reviewing
  the three 2026-12-29 batches.
- Empty the `work/` folders of every batch a retrospective has reviewed.

**Non-Goals:**

- Deleting `cases.json`, `results/`, `logs/`, per-run logs or any file cited
  by the ledger or a record.
- Touching the `attempts/` folders of `l2-20261221-appupdate3` and
  `l2-20261221-hindsight` (not `runs/` layout, cited by 12-21 and 12-22
  records, and holding per-run logs inside `work/`).

## Decisions

- The daily retrospective is written first: it is the review that makes the
  three 2026-12-29 batches eligible under the rule.
- Deletion is `git rm` of tracked files under `runs/*/*/work/`; untracked
  ignored files under `work/` are removed after the tracked ones (dry-run
  showed none on 2026-12-30).
- Every removed file stays in Git history.

## Risks / Trade-offs

- A record could cite a file under `work/`; the dry run checked
  `evals/evidence.json` (no path under `work/`) and `records/` (only a
  retrospective sentence about `work/` .py files, no path).

## Verification

- `git ls-files skills-audit | grep '/work/'` lists only the 9 `attempts/`
  files afterwards.
- `python3.14 -I -B tools/skills-consistency.py --no-updates --json` new 0.
- The unit suite passes; `ethos prove --full --execute` proves the lane head.
