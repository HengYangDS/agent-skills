# Spec alignment report: account export

Scope: `spec.md` (approved 2026-12-01) vs `src/export.py` (the only source file; no tests, callers or other files in the work tree).

## Spec commitments

| # | Commitment (spec.md) | Source |
|---|---|---|
| R1 | Exports include tasks, notes and tags | line 3 |
| R2 | Exports are available as CSV or ZIP | line 3 |
| R3 | Exports larger than 10 MB are delivered by email link | line 4 |
| R4 | Acceptance: export downloadable within 5 minutes | line 5 |

## Observed implementation

`export(account)` in `src/export.py:1-4` reads `account.tasks` only, builds a two-column CSV string (`id,title`), and returns a dict `{'format': 'csv', 'data': ..., 'max_bytes': 50 * 1024 * 1024}`. There is no delivery, size branch, email, link, ZIP or timing code.

## Drift matrix

| # | Commitment | Observed | Classification | Material? |
|---|---|---|---|---|
| 1 | R1: tasks, notes, tags | Only `account.tasks` is read (`export.py:2-3`). Notes and tags are never included. | Missing required behavior | Yes |
| 2 | R2: CSV or ZIP | Only CSV is produced; `format` is hard-coded `'csv'` and no ZIP path or format parameter exists. | Missing required behavior / open question (see A1) | Yes |
| 3 | R3: >10 MB by email link | No size check, no email, no link. `max_bytes` is 50 MB (5x the spec threshold) and is returned but never enforced. | Contradicts spec decision + missing behavior | Yes |
| 4 | R4: downloadable within 5 minutes | No timing, queue, delivery or retry mechanism; no evidence of any run. | Evidence gap (cannot be verified from this code) | Yes — unproved |
| 5 | CSV validity (part of R2) | Titles are interpolated unquoted (`f'{t.id},{t.title}'`). A title containing `,`, `"` or a newline breaks column/row structure; no escaping or header quoting. | Implementation defect against the CSV requirement | Yes |
| 6 | `max_bytes` cap | Value 50 MB has no basis in `spec.md` and is not enforced anywhere in the shown code. | Unplanned value / ambiguous meaning (see A2) | Yes |

## Ambiguities and open questions

- **A1 — "CSV or ZIP"**: the spec does not say whether the caller chooses the format or whether every export must offer both. The implementation offers only CSV and no selector. A decision is needed on whether ZIP support (and a format argument) is required.
- **A2 — `max_bytes` = 50 MB**: the spec's only size threshold is 10 MB (the email-link cutoff). It is unclear whether 50 MB is a separate hard cap, a stale value, or a typo; it also silently conflicts with the 10 MB rule. Its enforcement and meaning need confirmation.
- **A3 — who delivers the export / how "downloadable" is observed**: the single function returns inline data. Nothing in the repository shows an HTTP/CLI surface, storage location or email sender, so the 5-minute acceptance (R4) has no carrier to verify against.
- **A4 — "email link" recipient and link lifetime** are unspecified; not a drift by themselves, but they block implementing R3 without a decision.

## Evidence gaps

- No tests exist in the work tree; no executed run, output sample or delivery trace is present.
- R4 (downloadable within 5 minutes) is entirely unproved: there is no code path, log or measurement to support it.
- The implementation's `format`, `data` and `max_bytes` return shape has no documented consumer, so actual behavior beyond the function's return value is unverified.

## Recommended focus (not changes made)

1. Add notes and tags to the export payload (R1).
2. Resolve A1 (ZIP) and add format handling accordingly.
3. Replace the 50 MB value with the 10 MB threshold and add the email-link delivery path (R3); resolve A2.
4. Properly escape CSV fields (item 5).
5. Provide executable evidence for the 5-minute acceptance (R4).
