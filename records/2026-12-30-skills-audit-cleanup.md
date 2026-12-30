# 2026-12-30: skills-audit cleaned under the archive retention rule (second pass)

The owner said 「快进，然后清 skills-audit」 on 2026-12-30 10:00 CST. The rule
is in `evals/README.md`, written 2026-12-25 and applied once on 2026-12-26
(`records/2026-12-26-skills-audit-cleanup.md`). This record states how it
was read, what the dry run found, and what was removed.

## How the rule was read

- A batch folder keeps `cases.json`, `results/`, `logs/` and the per-run logs
  (`events.jsonl`, `err.txt`, `last.txt`, `out.txt`, `usage.json`) while any
  ledger row or record cites it; a batch that a retrospective has reviewed
  may have its `runs/<package>/<harness>/work` folders emptied.
- Retrospective coverage: the 2026-12-27 retrospective reviewed the batches
  then existing (`l2-20261225-evaluation-methodology`, `l2-20261226-update`,
  `l2-20261227-update`); the 2026-12-29 retrospective reviewed
  `l2-20261227-agent-swarm-readonly` and `l2-20261228-update`; the
  2026-12-30 retrospective reviews the three batches created after the
  12-05 one (`l2-20261229-update`, `l2-20261229-archify-update`,
  `l2-20261229-ddwg-update`).

## Dry run (before any deletion)

- 8 batches, 79 `runs/*/*/work` folders, 255 tracked files, 12.7 MB:
  `l2-20261225-evaluation-methodology` 3 files, `l2-20261226-update` 9,
  `l2-20261227-agent-swarm-readonly` 24, `l2-20261227-update` 15,
  `l2-20261228-update` 109 (9.13 MB), `l2-20261229-update` 79 (0.70 MB),
  `l2-20261229-archify-update` 13 (2.73 MB), `l2-20261229-ddwg-update` 3.
- No symlinks and no untracked ignored files under `work/`.
- `evals/evidence.json` has no path under `work/`; `records/` mentions
  `work/` only in a retrospective sentence about `.py` files, not a path.

## Applied

- 255 tracked files removed with `git rm`; the emptied `work/` folders are
  gone with them. The files stay in Git history and come back with
  `git checkout HEAD~1 -- <path>`.
- Kept: `cases.json`, `results/`, `logs/`, per-run logs outside `work/`, and
  every other batch folder.

## Not touched

- The `attempts/` folders of `l2-20261221-appupdate3` and
  `l2-20261221-hindsight` (9 tracked files): not in `runs/` layout, cited by
  2026-12-21 and 2026-12-22 records, and per-run logs sit inside their
  `work/` folders. The 2026-12-26 pass left them too.
- The non-batch folders (`dry/`, `functional-20261221/`,
  `necessity-20261221/`, `skills-consistency/`) and the top-level files.
