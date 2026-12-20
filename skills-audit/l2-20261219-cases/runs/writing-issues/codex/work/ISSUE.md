# Report exports time out after 30 seconds

The [user report](notes.md#L2) describes a timeout when exporting more than 10,000 rows. The [call notes](notes.md#L6) trace the regression to release 2.8.0, deployed on 2026-12-15.

**Expected outcome:** The export [completes or streams a download link](notes.md#L3).

## Reproduction and acceptance

1. Select a report with more than 10,000 rows.
2. Start the export.

- [ ] Mark Done only if the export completes or the user receives a streamed link that downloads the report. A timeout fails the check.

## Evidence

The [export log](logs/export-2026-12-18.log#L1) records `status=timeout elapsed=31.4s`. The [2026-12-18 call notes](notes.md#L4) quote `TimeoutError: export took 31.4s` at line 44, but the supplied log contains only line 1.

## Open items and owners

- Export endpoint: [reports team](notes.md#L5).
- Worker timeout fix: **unassigned**. The [notes](notes.md#L5) name no confirmed owner.
- Verify the quoted error against the original log: **unassigned**.
