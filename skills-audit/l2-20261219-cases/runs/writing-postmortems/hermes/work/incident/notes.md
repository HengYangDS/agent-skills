# Incident chat notes (2026-12-02)
- 09:12 Alice merged PR #318 (cache key change).
- 09:20 monitoring alerted: checkout error rate 18%.
- 09:25 Bob paged the on-call.
- 09:41 Alice rolled back release 4.2.1 to 4.2.0.
- 09:52 error rate back to 0.2%. Total customer impact: 32 minutes, about 4,100 failed checkouts.
- Mechanism: the new cache key omitted the currency, so prices were served in the wrong currency.
