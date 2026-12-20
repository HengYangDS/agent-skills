# Account export: specification alignment

**Verdict: material drift.** The exporter omits notes and tags, can split a task title across CSV columns, and returns large exports inline. The five-minute download target is unverified, not a measured failure.

**Scope.** The specification approved on 2026-12-01 (`spec.md:1`) defines intended behavior. The supplied implementation consists of `src/export.py`. I called `export(account)` locally with synthetic accounts. No caller, delivery service, tests or deployment evidence were supplied, so these results describe the function, not a running service.

## Findings and acceptance checks

| Approved commitment | Observed behavior and classification | Owner and verification |
| --- | --- | --- |
| Include tasks, notes and tags (`spec.md:3`) | **Important omission.** Only `account.tasks` is read. An account with all three categories yielded just task IDs and titles (`src/export.py:2–4`). | Exporter maintainer: verify that the downloaded artifact contains the expected records from all three categories, including when there are no tasks. |
| Preserve records in CSV (`spec.md:3`) | **Important data integrity defect.** Direct interpolation (`src/export.py:3`) produced `1,Plan, review` for one task titled `Plan, review`. A CSV reader parsed three fields under the two-field header `id,title`. | Exporter maintainer: round-trip titles containing commas, quotes and line breaks through a CSV reader and compare the recovered records with the originals. |
| Deliver exports larger than 10 MB by email link (`spec.md:4`) | **Important missing behavior in scope.** A CSV of 11,534,347 UTF-8 bytes returned inline as `data`. There is no size check or email handoff (`src/export.py:3–4`). `max_bytes` is metadata (50 × 1,024 × 1,024 = 52,428,800 bytes), not an enforced cap or routing threshold. | Delivery maintainer: exercise sizes just below, exactly at and just above the agreed threshold. For the oversized case, receive the email and download the correct export from its link. Verify any external routing caller separately. |
| Downloadable within five minutes (`spec.md:5`) | **Evidence gap.** Returning a string (`src/export.py:4`) does not demonstrate when a user can download it. No timed request, email or download evidence was supplied. | Acceptance tester: timestamp the request and first successful download on both ordinary and email-link paths, including email receipt for the latter. Compare elapsed time with five minutes using the agreed endpoints. |

## Questions for the specification owner

- **Format (`spec.md:3`):** Does “CSV or ZIP” permit either format, or must users be able to choose both? The function always returns CSV (`src/export.py:4`). ZIP support is absent, but that alone is not a confirmed violation. How should the three record types be represented in the chosen format?
- **Size (`spec.md:4`):** Does MB mean 1,000,000 or 1,048,576 bytes, and is size measured before or after packaging? “Larger than” is strict: equality does not require email. The probe exceeds either cutoff.
- **Timing (`spec.md:5`):** When does the clock start, and does availability mean the file is ready on the server or the user has a working download link? For emailed exports, does delivery time count?
