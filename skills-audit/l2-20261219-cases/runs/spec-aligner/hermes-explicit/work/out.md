# Spec alignment report: account export

Spec: `spec.md` (approved 2026-12-01)
Implementation reviewed: `src/export.py` (only file in `src/`; no tests present)
Date: 2026-12-19

## Drift summary

| # | Spec commitment (spec.md) | Observed in src/export.py | Classification | Severity |
|---|---|---|---|---|
| 1 | "Exports include tasks, notes and tags as CSV or ZIP." | Reads only `account.tasks`; header is `id,title` only. No `notes`, no `tags`, no ZIP path. | Missing required behavior | Material |
| 2 | "Exports larger than 10 MB are delivered by email link." | No size check, no email/link delivery. Returns `{'format':'csv','data':...,'max_bytes': 50*1024*1024}` — a 50 MB ceiling instead of the 10 MB email threshold. | Missing required behavior + contradicting limit | Material |
| 3 | "Acceptance: export downloadable within 5 minutes." | No download or delivery path exists to measure. | Evidence gap (unverifiable) | Material |
| 4 | (not in spec) | `max_bytes` = 50 MB introduced with no spec basis. | Unplanned scope / contradicts commitment 2 | Material |

## Detail

1. **Data coverage and formats (commitment 1).**
   - Tasks are exported with `id,title` only; any other task fields are dropped.
   - Notes and tags are not read at all (`account.tasks` is the only attribute accessed).
   - Only CSV is produced (`'format': 'csv'`); there is no ZIP branch or format selection.
   - Related implementation defect (not itself spec drift): CSV fields are joined without quoting or escaping, so a title containing a comma, quote or newline corrupts the row.

2. **Size threshold and delivery (commitment 2).**
   - The implementation defines `max_bytes = 50 MB` and returns raw data. Nothing compares export size to 10 MB and nothing produces an email link.
   - The 50 MB value is four times the spec's 10 MB threshold and has no stated purpose. Either the threshold is wrong or it is a separate undocumented cap; the spec does not mention a cap.
   - Because there is no delivery step, the "larger than 10 MB" branch cannot be observed at all.

3. **Download time acceptance (commitment 3).**
   - No code path, test or run record shows a download completing in under 5 minutes. This cannot be verified from source alone and must be measured against a real delivery path.

## Ambiguities in the spec

- **"as CSV or ZIP"**: could mean (a) either format is acceptable (CSV alone satisfies it), or (b) the user chooses CSV or ZIP and both must be supported. The ZIP mention likely pairs with per-entity files (tasks/notes/tags), but the spec does not say whether the three entities are one combined CSV or separate files inside a ZIP.
- **Scope of the email link**: whether only exports over 10 MB use email links (smaller ones downloaded directly) or every export is delivered by link is not stated; the spec only describes the >10 MB case.
- **"include tasks, notes and tags"**: which fields of each entity belong in the export is unspecified, so `id,title`-only for tasks may or may not be incomplete by intent.
- **No tie-break on the 50 MB value**: it is unclear whether this is a deliberate product cap that the spec should record or an implementation mistake.

## Evidence gaps

- No tests, fixtures or execution evidence in the repository.
- No delivery/email component to confirm the >10 MB behavior or the 5-minute acceptance.
- The 5-minute acceptance has not been measured.

## Open questions for the owner

1. Does "CSV or ZIP" require both formats, or is one acceptable?
2. Are tasks, notes and tags exported as one combined file or separate files?
3. Is the 50 MB `max_bytes` an intended cap, or should the limit be the spec's 10 MB email threshold?
4. What delivery mechanism (email provider, link expiry) is expected for the link path?
