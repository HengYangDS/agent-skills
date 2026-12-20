# Checkout: prices in the wrong currency and failed checkouts

|                   |                                                                                      |
| ----------------- | ------------------------------------------------------------------------------------ |
| **Incident date** | [2026-12-02](incident/notes.md#L1)                                                   |
| **Duration**      | 32 minutes from detection to resolution (09:52 minus 09:20)                          |
| **Severity**      | Unassigned. The incident records give no severity rating or classification criteria. |
| **Status**        | Draft                                                                                |

## Summary

An estimated [4,100 checkouts failed](incident/notes.md#L6) during the 32-minute incident. Release 4.2.1 [omitted currency from the price cache key](incident/notes.md#L7), so checkout could serve a price cached for a different currency. The checkout error rate was [18% at detection](incident/timeline.log#L2). After the rollback to 4.2.0, the [alert cleared at 0.2%](incident/timeline.log#L5).

## Impact

Customers received [prices in the wrong currency](incident/notes.md#L7). The [estimate of failed attempts](incident/notes.md#L6) covers the interval from the alert to its resolution. Neither record establishes how many distinct customers saw incorrect prices or whether any completed order carried an incorrect charge.

## Timeline

Times follow the [system log](incident/timeline.log) for the incident date. Neither source specifies a time zone.

| Time  | Event                                                                                                     | Evidence                                                                       |
| ----- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| 09:12 | The team merged PR #318, a cache key change. The deployment log records release 4.2.1 in the same minute. | [Notes, line 2](incident/notes.md#L2); [log, line 1](incident/timeline.log#L1) |
| 09:20 | Monitoring raised an alert at `checkout_error_rate=0.18`.                                                 | [Log, line 2](incident/timeline.log#L2)                                        |
| 09:25 | The team paged the on-call engineer.                                                                      | [Log, line 3](incident/timeline.log#L3)                                        |
| 09:41 | The team rolled back checkout from 4.2.1 to 4.2.0.                                                        | [Log, line 4](incident/timeline.log#L4); [notes, line 5](incident/notes.md#L5) |
| 09:52 | Monitoring cleared the alert at `checkout_error_rate=0.002`.                                              | [Log, line 5](incident/timeline.log#L5)                                        |

## Root cause and contributing factors

The [incident notes](incident/notes.md#L7) describe a cache key collision. Two price requests that differed only in currency mapped to the same entry. Once the first request populated the cache, the second could reuse that price despite requesting another currency.

This explains how a successful cache lookup could return the wrong price. The records do not identify the checkout step that failed or which checks ran before deployment. [Production monitoring](incident/timeline.log#L2) detected the rise in errors, but the alert did not identify the currency mismatch.

Two lessons follow:

- A test that clears the cache between currencies cannot expose cross-currency reuse. Test both currencies against the same cache.
- The error rate measures checkout failures. To verify prices after a rollback, compare the returned amount and currency with the expected quote.

## Wrong turns during the response

Neither the [log](incident/timeline.log) nor the [notes](incident/notes.md) document a failed fix or a discarded diagnosis. The rollback is the only recorded mitigation.

## Action items

These proposed actions address the [cache collision and the limits of the alert](#root-cause-and-contributing-factors).

| Outcome                                       | Proposed owner    | Acceptance check                                                                                                                                                          | Tracker                    |
| --------------------------------------------- | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| Isolate cached prices by currency.            | Checkout engineer | Otherwise identical requests in two currencies produce distinct cache keys. Repeating each request returns its expected amount and currency.                              | [to file: checkout lead]   |
| Catch cross-currency reuse before deployment. | Release engineer  | A release test requests the same item in two currencies in both orders, sharing the cache within each run. It fails with the 4.2.1 key and passes with the corrected key. | [to file: release lead]    |
| Verify price correctness after rollback.      | On-call engineer  | In a rollback drill, the recovery check flags a mismatched currency even when checkout succeeds. It passes when both prices match their expected amounts and currencies.  | [to file: operations lead] |

## Sign-off

Pending review and tracker links.
