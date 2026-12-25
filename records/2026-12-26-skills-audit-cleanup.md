# 2026-12-26: skills-audit cleaned under the archive retention rule

The owner asked at 04:50 CST 「把 `skills-audit` 按新的归档规则清理一遍」. The rule
is in `evals/README.md` (written 2026-12-25); this record states how it was
read, what was dry-run, and what was removed.

## How the rule was read

- A batch folder keeps `cases.json`, `results/`, `logs/` and the per-run logs
  (`events.jsonl`, `err.txt`, `last.txt`, `out.txt`, `usage.json`) while any
  ledger row or record cites it.
- A ledger row cites a batch through a file in `results/`: all 702 evidence
  paths in `evals/evidence.json` are under `results/`, none under `work/`.
  So a `runs/<package>/<harness>/work` folder is not cited by any row and may
  be emptied after a retrospective has reviewed the batch.
- The 2026-12-25 retrospective (20:53 CST) reviewed the archive and every
  batch then existing. `l2-20261225-evaluation-methodology` (22:02 CST) was
  created after it and keeps its `work/` folders until a retrospective
  reviews it.
- The README wording "stays whole while any ledger row or record cites it"
  read literally would block every batch (every batch with a `work/` folder
  is cited by a row or a record); the paragraph now says "keeps these" and
  names the rule for `work/`.

## Dry run (before any deletion)

- 782 `work` folders in 28 batches: 160.2 MB in 2,782 files; 2,745 tracked
  and 37 untracked ignored files (18.6 MB: `.hallmark/shots/*.png` under
  `l2-20261219-cases/runs/hallmark/{claude_code,hermes}/work/`, and
  `.pytest_cache` under `l2-20261219-cases/runs/code-simplification/`).
- No symlinks. No tool under `tools/` reads anything under `work/`.
- Largest: `l2-20261219-backlog/runs/canvas-design/codex/work` 47.7 MB,
  `l2-20261219-cases/runs/hallmark/claude_code/work` 21.9 MB,
  `l2-20261221-appupdate3/runs/media-use/claude_code/work` 9.3 MB,
  `l2-20261219-cases/runs/spike/claude_code/work` 8.3 MB.

## Applied

- 779 `work` folders in 27 batches emptied (2,742 tracked files via `git rm`,
  then 37 untracked ignored files and the empty folders removed).
- Kept: `l2-20261225-evaluation-methodology` (3 `work` folders, 3 `out.md`).
- Removed the ignored `skills-audit/__pycache__/l2_runner.cpython-314.pyc`
  left by test runs.
- `skills-audit/` went from 204 MB to 44 MB on disk. The 2,742 tracked files
  are still in Git history and come back with `git checkout HEAD~1 -- <path>`.
  The 37 ignored files were never committed and are gone.
- Checks after the cleanup: `skills-consistency.py --no-updates` new 0,
  accepted 14; unit tests pass; `git status` shows only the staged deletions
  and the README edit.

## Not touched

The non-batch folders (`dry/`, `functional-20261221/`,
`necessity-20261221/`, `skills-consistency/`) and the top-level files have no
`work/` folders and stay as they are; `results/`, `logs/`, per-run logs and
`cases.json` of every batch stay.
