#!/usr/bin/env python3
"""Parse the CSV with stdlib csv.reader, single thread; print rows, sum, elapsed."""
import csv
import sys
import time

path = sys.argv[1]
raw = len(sys.argv) > 2 and sys.argv[2] == "raw"  # rows only, no float conversion
t0 = time.perf_counter()
rows = 0
total = 0.0
with open(path, newline="") as f:
    r = csv.reader(f)
    header = next(r)
    amount = header.index("amount")
    for row in r:
        rows += 1
        if not raw:
            total += float(row[amount])
elapsed = time.perf_counter() - t0
print("rows=%d total=%.2f elapsed_s=%.4f" % (rows, total, elapsed))
