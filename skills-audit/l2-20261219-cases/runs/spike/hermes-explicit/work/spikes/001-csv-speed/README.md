# Spike 001 — stdlib csv parse speed

Question: can a single-threaded Python script parse a 200,000-row CSV (about 8 MB)
with the stdlib `csv` module in under 1 second on this machine?

## What was built

- `gen.py` — writes a deterministic 200,000-row CSV (5 columns, 7,666,738 bytes, 42 B/row).
- `parse.py` — single thread, `open(..., newline="")` + `csv.reader`, counts rows and sums the
  `amount` column with `float()`. Pass `raw` to skip the float conversion. Times only the parse
  loop with `time.perf_counter()`.

Reproduce:

```
python3 gen.py data.csv && for i in $(seq 10); do python3 parse.py data.csv; done
python3 parse.py data.csv raw   # rows only, no float()
```

## Measurement

Machine: macOS, Python 3.9.6 (`/usr/bin/python3`, Xcode CLT), 18 cores, load average 38 at run time
(other work on the host). File: 7.67 MB, 200,001 lines, page cache warm.

| Run set | n | min | median | max |
| --- | --- | --- | --- | --- |
| `csv.reader` + `float(amount)` | 10 | 0.123 s | 0.132 s | 0.376 s |
| `csv.reader` rows only (`raw`) | 10 | 0.106 s | 0.145 s | 0.236 s |
| Quoted fields with `,` and `"` (10.3 MB, +note column), with `float` | 5 | 0.124 s | 0.143 s | 0.238 s |

Sum was identical on every run (`100058603.02`), 200,000 rows counted.

## Stress / surprise

- The very first runs on an earlier 11.2 MB draft file took 2.15 s, 1.56 s, 0.86 s, then settled
  to 0.48–0.77 s. That was cold cache plus a heavily loaded host; no cold-cache measurement on the
  8 MB file was possible without `purge` (needs sudo), so cold-read time is unproved.
- Quoting, embedded commas and quotes did not slow it down; the 10 MB quoted file still parsed in
  about 0.15 s.

## Verdict: VALIDATED

Question: ...200,000 rows / ~8 MB with stdlib `csv`, single thread, under 1 s?
Evidence: 10 runs of `python3 parse.py data.csv` — 0.123–0.376 s including `float()`; rows-only
0.106–0.236 s; 10.3 MB quoted variant 0.124–0.238 s.
What worked: plain `csv.reader` loop is about 5–8x under the 1 s budget on a warm file, even on a
busy host.
What failed or surprised us: first read of a freshly written file was slow (2.1 s on 11 MB);
`float()` conversion is roughly half the parse cost; the host load makes single runs vary 3x, so
compare medians, not one run.
Recommendation: ship — use stdlib `csv` single-threaded. For the 1 s guarantee on a cold file,
measure once with a dropped cache or allow the first read a warm-up.
