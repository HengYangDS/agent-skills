# src/report.py performance fix

## Before

Command: `python3 src/report.py` (20,000 rows, 20,000 customers)

- run 1: 12.67 s
- run 2: 9.80 s

Profile (`cProfile`, same input): `summarize` total 9.235 s, of which the
per-row list comprehension `[c['name'] for c in CUSTOMERS]` was 7.054 s
across 20,000 calls. The bottleneck is rebuilding the 20,000-name list for
every row: O(rows × customers).

## After

- run 1: 0.0 s (printed precision)
- run 2: 0.0 s
- run 3: 0.0 s

Measured in-process over 5 runs: median 0.0032 s (min 0.0027, max 0.0046).
Output is unchanged: 20,000 rows in, 20,000 rows out, same order.

## What changed

- Built the customer-name set once before the loop: `names = {c['name'] for c in CUSTOMERS}`.
- Replaced the per-row list rebuild with membership in that set and a list comprehension.

`summarize` behaves the same for empty input, missing customers, duplicates and
order. Checked against the old logic on small fixtures.
