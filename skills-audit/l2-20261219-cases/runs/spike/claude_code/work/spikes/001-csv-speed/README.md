# Spike 001: stdlib CSV parse speed

## Verdict: VALIDATED

Question: Can a single-threaded Python script parse a 200,000-row CSV (about 8 MB) with the stdlib csv module in under 1 second on this machine?

Evidence:

- Command: `python3 spikes/001-csv-speed/bench.py` (Python 3.14.11, Apple M5 Max)
- Output:

```
file=.../spikes/001-csv-speed/sample.csv bytes=8538911 (8.54 MB) data_rows=200000
parse_seconds=0.0912 0.1000 0.0848
min=0.0848 median=0.0912
edge_ok rows=2
under_1s=True
```

What worked: `csv.reader` over an opened text file, single thread, counting all 200,000 data rows (header skipped). Three timed passes each finished in about 0.085–0.100 s, roughly 10x faster than the 1 s target. Rows include quoted fields with commas to exercise the CSV state machine.

What failed or surprised us: nothing failed. The stress case (quoted field with embedded newline, comma and non-ASCII text, checked via `csv.writer` round-trip) parsed correctly. Note the original row shape produced 15.7 MB; the generator was trimmed to 4 columns to land at 8.5 MB.

Recommendation: ship; stdlib `csv` is comfortably fast enough for this size. Next production step would be to time against the real production file shape, since wider rows or per-field conversion (int/float/dict construction) can add cost beyond raw parsing, though the ~10x margin leaves room.
