# Tasks

## 1. Rebind the ledger rows

- [x] 1.1 `evals/evidence.json`: the 31 L2 rows of the 12 updated packages carry
      the new content hash, `since` 2026-12-28; done when the consistency check
      reports no `evidence_expired` for them.

## 2. Rerun the L2 real tasks

- [x] 2.1 `skills-audit/l2-20261228-update/cases.json` holds the 12 packages'
      cases; done when `l2_runner.py summary` sees the batch.
- [x] 2.2 codex, hermes and claude_code results exist for each of the 31 rows;
      done when `results/` holds 31 files with a verdict.

## 3. Record and verify

- [x] 3.1 `records/2026-12-28-update.md` names the update list and the rerun
      results.
- [x] 3.2 `python3.14 -I -B -m unittest discover -s tools -p 'test_*.py'` and
      `ethos prove --readiness --execute` pass on this lane head.

Workflow follow-up, not tasks: archive, one full proof of the archive head, landing on `dev`,
and the Lane's retirement.
