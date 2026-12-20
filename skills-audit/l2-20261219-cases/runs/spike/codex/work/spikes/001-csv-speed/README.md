# Spike 001: Single-threaded CSV parsing

## Verdict: VALIDATED

**Question:** Can one Python thread parse a 200,000-row CSV of about 8 MB with the standard library in under 1 second on this machine?

**Result:** All three passes finished in under 1 second. The slowest took 0.071533 s.

## What I built

`bench.py` generates a temporary UTF-8 CSV with no header. Each row has a unique six-digit ID, a date, a quoted city and country, a price and a status. Each row occupies 40 bytes including the line feed: 200,000 × 40 = 8,000,000 bytes.

Each pass uses `time.perf_counter()` to measure elapsed time from opening the file through closing it. One thread streams every row with `csv.reader`, counts it and checks that `"Paris, FR"` stays in one of five fields. The script also checks the file size and final row count. Python startup, file generation and cleanup are outside the timer.

## Measurement

2026-12-20 00:01 UTC+08:00, Apple M5 Max, macOS 27.2.1 (arm64), CPython 3.15.3. From the workspace root:

```console
$ /usr/bin/nice -n 15 /opt/homebrew/bin/python3 -IB spikes/001-csv-speed/bench.py
Run 1: 200,000 rows, 8,000,000 bytes, 0.071533 s
Run 2: 200,000 rows, 8,000,000 bytes, 0.070062 s
Run 3: 200,000 rows, 8,000,000 bytes, 0.069057 s
```

All checks passed, including the embedded comma. The file was freshly written and reused, so the OS could serve it from cache. This does not establish cold-disk latency or end-to-end import time. Start with `csv.reader`; measure a representative file with any required conversions and writes before setting an import deadline.
