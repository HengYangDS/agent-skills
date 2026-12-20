#!/usr/bin/env python3
"""Generate a deterministic 200,000-row CSV of about 8 MB."""
import csv
import random
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "data.csv"
ROWS = 200_000
rng = random.Random(20261219)
STATUS = ["new", "paid", "shipped", "refund"]

with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "date", "name", "amount", "status"])
    for i in range(ROWS):
        # ~42 bytes/row: 200k rows land near 8 MB.
        w.writerow([
            i,
            "2026-12-19",
            "u%05d" % (i % 99991),
            "%.2f" % (rng.random() * 1000),
            STATUS[i % 4],
        ])
