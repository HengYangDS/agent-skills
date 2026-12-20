# Spike 001 — CSV parse speed

## Question

Can a single-threaded Python script parse a 200,000-row CSV (~8 MB) with the stdlib `csv` module in under 1 second on this machine?

## What I built

`run.py` — the smallest runnable test:

- Generates `data.csv` (200,000 rows + header, 5 columns, 9,407,812 bytes ≈ 9.4 MB) with `csv.writer` if it is missing.
- Parses it five times with `csv.reader` in a plain single-threaded loop, counting rows.
- Reports every run, median and min; prints `VALIDATED` when the median is under 1.0 s.

Run it with `python3 run.py` (or `/opt/homebrew/bin/python3.14 run.py`). `data.csv` is regenerated on demand and is not kept in the repo.

## Measurement

Host: MacBook Pro, Apple M5 Max, macOS 27.2.1. Idle machine, warm page cache after the first run.

| Python | Runs (s) | Median | Min | Rows parsed |
| --- | --- | --- | --- | --- |
| 3.9.6 (`/usr/bin/python3`) | 0.086, 0.084, 0.105, 0.103, 0.131 | 0.103 s | 0.084 s | 200,001 |
| 3.14.11 (`/opt/homebrew/bin/python3.14`) | 0.074, 0.076, 0.073, 0.073, 0.072 | 0.073 s | 0.072 s | 200,001 |

Both runs parsed the 9.4 MB file, which is slightly larger than the 8 MB premise, so the result is a conservative bound. Parsing only — no type conversion, no per-field work beyond iterating rows.

## Verdict

**VALIDATED** — 0.10 s median on system Python 3.9.6 and 0.07 s on Python 3.14.11 for a 9.4 MB, 200,000-row CSV, roughly 10× under the 1 s budget, single-threaded, stdlib only.
