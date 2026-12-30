## 1. Removal

- [x] 1.1 Remove the three packages with `skills-manager-cli skills remove --yes` and verify the links, DB rows and catalogs no longer list them.
- [x] 1.2 Remove their 9 L2 rows from `evals/evidence.json` and their 3 accepted entries from `tools/skills-consistency.json`.
- [x] 1.3 Add `records/2026-12-30-retire-emilkowalski.md`.
- [x] 1.4 The unit suite passes and the consistency check reports no new finding.
