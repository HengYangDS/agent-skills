# `src/report.py` optimization

## Bottleneck

`summarize()` rebuilt `[c['name'] for c in CUSTOMERS]` (20,000 names) for every one of the 20,000 input rows: 400 million list-appends plus linear membership scans. `cProfile` attributed 10.34 s of the 10.35 s run to `summarize`.

## Change

Built the customer-name lookup once per call as a set instead of rebuilding a list per row:

```python
def summarize(rows):
    names = {c['name'] for c in CUSTOMERS}
    return [r for r in rows if r['customer'] in names]
```

Membership semantics are unchanged (names are strings; order and duplicates of matching rows are preserved). The set is built inside the function so it still reflects `CUSTOMERS` if that module global is changed between calls.

## Timings

Same script, same 20,000-row input (`cust0`..`cust24999`), Python 3.14.11, macOS, three runs each.

| | Baseline | After |
|---|---|---|
| `python3 src/report.py` wall time (3 runs) | 13.79 s, 10.67 s, 12.56 s (script-reported: 13.73, 10.63, 12.51) | 0.06 s, 0.06 s, 0.06 s (script-reported: 0.0) |
| `summarize()` alone (median of 20 calls) | ~10.35 s (cProfile, single run) | 2.43 ms (min 2.04 ms) |

Output is identical: the post-change result for the script's input equals a JSON snapshot of the pre-change result (20,000 rows).

## Left as is

The `__main__` demo still uses the same input generator and prints the same result count. No tests existed in the directory; the snapshot comparison was the check.
