# Tasks

## 1. Pin and batch

- [x] 1.1 Move the `hengyangds--data-department-work` pin in `governance/intent.toml` to v11.4.0 `83dfcf85`.
- [x] 1.2 Add `skills-audit/l2-20261231-ddwg-update/cases.json` with the case from `l2-20261229-ddwg-update`.
- [x] 1.3 Run the 3 rows on claude_code, codex and hermes and record the results in the batch.

## 2. Ledger and record

- [x] 2.1 Rebind the 3 rows in `evals/evidence.json` to the new content hash and results.
- [x] 2.2 Add `records/2026-12-31-ddwg-update.md`.
- [x] 2.3 The consistency check reports no pin drift or expired row for the package; the unit suite passes.

Workflow follow-up, not tasks: archive the Change, proof the archive head, land
on `dev`, publish dev and main, and retire the Lane.
