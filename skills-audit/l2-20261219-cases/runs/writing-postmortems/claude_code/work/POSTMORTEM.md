# Checkout service: prices served in the wrong currency after release 4.2.1

| | |
|---|---|
| **Incident date** | 2026-12-02 |
| **Duration** | 32 minutes (09:20 detection to 09:52 resolution) |
| **Severity** | Unassigned: the evidence does not state an org severity taxonomy |
| **Status** | Draft |

## Summary

Release 4.2.1 went out at 09:12 with a changed cache key. The new key omitted the currency, so cached prices were served in the wrong currency. The checkout error rate reached 18% at 09:20 and returned to its 0.2% baseline at 09:52, after the release was rolled back to 4.2.0. During the 32 minutes of customer impact, about 4,100 checkouts failed (estimate from the incident notes). The service is back on 4.2.0; the cache key defect has not been fixed.

## Impact

- Checkout error rate peaked at 18%, against a baseline of 0.2% (evidence: alert lines in `incident/timeline.log`).
- About 4,100 checkouts failed over 32 minutes (estimate, source: `incident/notes.md`).
- Customers saw prices in the wrong currency. How many page views showed a wrong price, and whether any order was placed at a wrong price, is not stated in the evidence.
- No evidence of data loss is recorded. The evidence does not state what was checked for it.

## Timeline

All entries are from `incident/timeline.log`; the merge at 09:12 is only in `incident/notes.md`.

| Time | Event | Evidence |
|---|---|---|
| 09:12 | Release 4.2.1 deployed; the release carried a cache key change (PR #318, merged at 09:12) | `timeline.log` line 1; `notes.md` line 2 |
| 09:20 | Alert: `checkout_error_rate=0.18` | `timeline.log` line 2 |
| 09:25 | On-call paged | `timeline.log` line 3; `notes.md` line 4 |
| 09:41 | Release rolled back from 4.2.1 to 4.2.0 | `timeline.log` line 4 |
| 09:52 | Alert resolved: `checkout_error_rate=0.002` | `timeline.log` line 5 |

## Root cause and contributing factors

The new cache key omitted the currency, so a cached price created for one currency was served for requests in another (`incident/notes.md`, line 7). The defect lived in the cache key definition changed by PR #318.

The evidence records which layer caught the incident: the 09:20 alert on the checkout error rate. It does not record which check layer missed the defect before deploy, and the PR diff and test results are not in the evidence. Whether a test covered the cache key, and whether the key change was reviewed against its callers, is therefore unproved.

## Wrong turns during the response

The evidence records no wrong fix or false theory. The first recorded remediation was the rollback at 09:41, which resolved the alert at 09:52.

## Action items

Each item is unowned until filed. The tracker links do not exist yet, which keeps this postmortem in Draft.

1. Include the currency in the cache key. Owner: checkout service team. Acceptance: a test serves the same product in two currencies and fails if the currency is removed from the key. [to file: incident owner]
2. Decide whether the cache key should be shared across currencies at all, and write the decision into the cache contract. Owner: checkout service architecture role. Acceptance: a recorded decision naming the key fields, linked from the cache module. [to file: incident owner]

## Sign-off

No review recorded yet.
