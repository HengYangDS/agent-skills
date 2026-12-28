# Design: rebind and rerun the 12 updated skills

## Context

`evals/evidence.json` binds each deployed package × harness L2 row to the
Manager's `content_hash`. Decision `decisions/2026-12-19-update-release-age.md`
says that after an update the package's rows bind to the new content hash (a
passed row returns to pending) until a real task passes at the new content.
The 12 updated packages whose content hash changed have 31 rows; the consistency
check reports them as `evidence_expired`.

## Goals / Non-Goals

**Goals:**

- All 31 rows bound to the new content hashes and judged by a real task at the
  new content, archived in `skills-audit/l2-20261228-update/`.

**Non-Goals:**

- Updating the `hengyangds--data-department-work` pin in `governance/intent.toml`.
- Removing the three `source_gone` skills or forcing `tt-a1i--archify` past
  `held_back_removals`.

## Decisions

- Reuse the same cases and the single `skills-audit/l2_runner.py` as the earlier
  update batches (`l2-20261224-update`, `l2-20261225-update`, `l2-20261226-update`).
- claude_code runs as subagents of this session; codex and hermes run through the
  runner's `codex-loop` / `hermes-loop`.
- Append the new result path to each row's `evidence` and keep the earlier paths,
  as the 2026-12-25 update record did.

## Risks / Trade-offs

- The hermes-agent upstream repository is large and its git endpoint is slow
  (one `ls-remote` took 72 s); reruns could hit timeouts and be retried.

## Verification

- `skills-consistency.py --no-updates --json` reports `new: 0` for these rows
  (only the `pin_drift` for `hengyangds--data-department-work` remains, out of scope).
- The 31 results in `skills-audit/l2-20261228-update/results/` all have a verdict.
