# Checkout service: prices served in the wrong currency after release 4.2.1

| | |
|---|---|
| **Incident date** | 2026-12-02 |
| **Duration** | 32 minutes (detection 09:20 to resolution 09:52) |
| **Severity** | Unassigned: no org taxonomy is recorded in the evidence |
| **Status** | Draft |

## Summary

Release 4.2.1 shipped a cache key that omitted the currency, so checkout served prices in the wrong currency. Checkout error rate reached 18% at 09:20, about 4,100 checkouts failed over 32 minutes, and rolling back to 4.2.0 returned the error rate to 0.2% at 09:52. All figures come from `incident/notes.md` and `incident/timeline.log`.

## Impact

About 4,100 checkouts failed between 09:12 and 09:52 (`incident/notes.md`). The error rate was 18% when monitoring alerted at 09:20 and 0.2% after rollback at 09:52 (`incident/timeline.log`). The evidence does not say whether customers who received wrong-currency prices were charged incorrectly, nor whether any data was lost; neither has been checked.

## Timeline

All times are from `incident/timeline.log` unless marked otherwise.

- 09:12: release 4.2.1 deployed. The same minute, `incident/notes.md` records the cache key change (PR #318) merged.
- 09:20: monitoring alert `checkout_error_rate=0.18`.
- 09:25: on-call paged (`incident/notes.md`; not in the log).
- 09:41: rolled back from 4.2.1 to 4.2.0.
- 09:52: alert resolved, `checkout_error_rate=0.002`.

## Root cause and contributing factors

The new cache key omitted the currency. Cached prices were therefore served for a different currency than the request asked for, and checkout failed at 18% (`incident/notes.md`).

The evidence does not record which layer of checking, if any, should have caught the missing key field before the merge. It also does not record the rollback mechanism or how long it took to reach the rollback decision: 21 minutes passed between the 09:20 alert and the 09:41 rollback, and the log gives no entries in between beyond the 09:25 page.

## Wrong turns during the response

None are recorded in the evidence. `incident/timeline.log` shows only the alert, the page, the rollback and the recovery.

## Action items

Each item is a proposal from the evidence above and is not yet filed. Roles are given in place of names.

- Include the currency in the cache key. Owner: checkout service team. Acceptance check: a test that requests one currency, then another, and receives each currency's own price. [to file: release owner files it]
- Add a pre-release check that fails when a cached price is returned in a currency other than the one requested. Owner: checkout service team. Acceptance check: the check fails on release 4.2.1's key and passes on the corrected key. [to file: release owner files it]
- Record whether customers were charged wrong-currency amounts during 09:12 to 09:52, and whether any were refunded. Owner: payments team. Acceptance check: a written finding covering that window. [to file: incident owner files it]

## Sign-off

None yet. The document stays Draft until the action items are filed and linked.
