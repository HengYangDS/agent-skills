# Spec alignment report: src/export.py vs spec.md

Scope: `src/export.py` (191 bytes, the only file under `src/`) compared with `spec.md` (approved 2026-12-01). Read-only; no code or spec changed.

## Verdict

Material drift. The implementation covers only part of the first spec bullet and contradicts the second; the acceptance criterion has no implementation or evidence behind it.

## Material drift

| # | Spec requirement | Implementation (src/export.py) | Gap |
| --- | --- | --- | --- |
| 1 | Exports include tasks, notes and tags | Only `account.tasks` is read; rows are `id,title` | Notes and tags are absent |
| 2 | ... as CSV or ZIP | Returns only `{'format': 'csv', ...}`; no ZIP path exists | ZIP output is not implemented |
| 3 | Exports larger than 10 MB are delivered by email link | No size check, no email, no link; returns `max_bytes: 50 * 1024 * 1024` inline in the response | Threshold is 50 MB instead of 10 MB, and the >10 MB path is inline data rather than an emailed link |
| 4 | Acceptance: export downloadable within 5 minutes | No delivery, timing, or test code; nothing measures elapsed time | No evidence this can be met or is met |

## Evidence gaps

- No tests, callers, config, or docs exist in the tree (`spec.md` and `src/export.py` only), so the 5-minute acceptance claim cannot be checked either way.
- `max_bytes` is only a returned value; nothing enforces it, so the effective size limit is unproven.
- The CSV builder does no quoting or escaping: a title containing a comma, quote or newline produces malformed CSV. The spec does not state an encoding, but "as CSV" implies a parseable file.

## Ambiguities in the spec

- "CSV or ZIP": is the format the caller's choice, a default, or decided by size?
- "larger than 10 MB": measured on the raw export, the compressed ZIP, or the final email attachment?
- "delivered by email link": which address, which mail service, how long the link stays valid, and what the API returns instead of the data are all unspecified.
- "downloadable within 5 minutes": from request, from export completion, or from email send? No measurement point is defined.
- No column schema is given for tasks, notes or tags, so the `id,title` shape cannot be judged against the spec.
- No ZIP contents layout (file names, structure) is specified.
