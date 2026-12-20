# `summarize` performance

On the example in `src/report.py` (20,000 rows and 20,000 customers), median wall time fell from **5.595 seconds to 3.273 milliseconds**, about **1,710× faster** (before median divided by after median).

| Version | Run 1 (ms) | Run 2 (ms) | Run 3 (ms) | Median (ms) |
| --- | ---: | ---: | ---: | ---: |
| Before | 5,648.136 | 5,595.143 | 5,566.959 | 5,595.143 |
| After | 3.667 | 3.264 | 3.273 | 3.273 |

## Bottleneck and fix

A separate `cProfile` run showed that rebuilding the customer-name list took 8.319 of 9.920 seconds (83.9%). The original loop built the list 20,000 times, reading 20,000 × 20,000 = 400 million names before counting the linear searches.

`summarize` now builds one set of names per call and filters the rows in order. The new profile showed one set construction. For string names, expected work falls from O(rows × customers) to O(rows + customers). The set uses more space per distinct name than a list, but rebuilding it per call picks up changes to `CUSTOMERS` without a stale cache.

## Measurement and checks

Each run used a fresh CPython 3.11.18 process on macOS arm64 with `PYTHONHASHSEED=0`. `time.perf_counter_ns()` measured one unprofiled `summarize(rows)` call, including set construction after the change. Imports, input generation and output checks were outside the timer.

All 20,000 example rows matched. Each run returned the original row objects in order. A separate mixed-input check confirmed that unmatched rows were skipped and repeated rows retained. Customer-list passes for those four rows dropped from four to one. Both versions also passed checks for empty inputs, changed customers between calls and a missing `customer` key.
