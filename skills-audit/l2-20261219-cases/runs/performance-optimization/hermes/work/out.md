# src/report.py performance

## Timings

Command: `python3 src/report.py` (20,000 rows, 20,000 customers; prints result count and elapsed seconds)

| | Run 1 | Run 2 | Run 3 |
| --- | --- | --- | --- |
| Before | 9.46 s | — | — |
| After | 0.02 s | 0.00 s | 0.00 s |

Result count is 20000 before and after.

## Bottleneck

`summarize` rebuilt `[c['name'] for c in CUSTOMERS]` for every row and did a linear
`in` scan of that list: O(rows × customers) = 20,000 × 20,000 name comparisons.

## Change

- Build the customer-name set once at module level (`_NAMES = {c['name'] for c in CUSTOMERS}`),
  after `CUSTOMERS` is defined.
- Replace the per-row list build plus linear scan with a set membership test.

Behaviour is unchanged: same rows, same order, duplicates kept.

Caveat: `_NAMES` is computed at import time, so mutating `CUSTOMERS` afterwards is no longer
reflected. No code in this directory does that.
