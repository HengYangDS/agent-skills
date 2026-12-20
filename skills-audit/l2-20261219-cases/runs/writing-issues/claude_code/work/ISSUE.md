# Export of reports with more than 10,000 rows times out after 30 seconds

**Type:** Bug

## Symptom

Exporting a report with more than 10,000 rows times out after 30 seconds. The call notes quote the error as `TimeoutError: export took 31.4s`.

## Outcome

Exporting a report with more than 10,000 rows completes or streams a download link, instead of timing out after 30 seconds. This fixes a regression introduced in release 2.8.0 (deployed 2026-12-15).

## Acceptance

- [ ] Exporting a report with more than 10,000 rows completes, or streams a download link, instead of timing out after 30 seconds.
- [ ] Re-exporting the report from the 2026-12-18 log record (`rows=12450`) completes, and the export log records no `status=timeout` entry for it.

## Reproduction

1. Export a report with more than 10,000 rows. The 2026-12-18 log record shows `rows=12450`.

The call notes record no other reproduction details.

## Expected

The export completes or streams a download link (per the 2026-12-18 bug report call).

## Actual

The export times out after 30 seconds. The log record is `2026-12-18T10:02:11Z export rows=12450 status=timeout elapsed=31.4s`.

## Environment

Release 2.8.0, deployed 2026-12-15. The call notes record no other environment details.

## Evidence

- Call notes from the 2026-12-18 bug report call: `notes.md`.
- Export log: `logs/export-2026-12-18.log` line 1: `2026-12-18T10:02:11Z export rows=12450 status=timeout elapsed=31.4s`.
  The call notes cite line 44 of this log and quote `TimeoutError: export took 31.4s`; the file present here has one line, which records `status=timeout elapsed=31.4s` without the error string.
- Regression introduced in release 2.8.0, deployed 2026-12-15 (call notes).

## Open items

- Who fixes the worker timeout: unassigned. The export endpoint is owned by the reports team, and nobody has confirmed who fixes the worker timeout.
- Log citation mismatch: confirm whether line 44 in the original log is the cited entry. Owner: unassigned.
- Reproduction details beyond the row count (which report, client, environment): not recorded in the call notes. Owner: unassigned.
