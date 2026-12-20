"""Spike 001: can stdlib csv parse 200k rows (~8 MB) in under 1s, single-threaded?"""

import csv
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "data.csv")
ROWS = 200_000
HEADER = ["id", "name", "amount", "date", "city"]


def generate():
    with open(CSV_PATH, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for i in range(ROWS):
            w.writerow([
                i,
                f"user{i:05d}",
                f"{i * 1.37:.2f}",
                f"2026-{(i % 12) + 1:02d}-{(i % 28) + 1:02d}",
                ["Beijing", "Shanghai", "Shenzhen", "Chengdu"][i % 4],
            ])


def parse():
    n = 0
    with open(CSV_PATH, newline="") as f:
        for row in csv.reader(f):
            n += 1
    return n


def main():
    if not os.path.exists(CSV_PATH):
        generate()
    size = os.path.getsize(CSV_PATH)
    runs = [0.0] * 5
    for k in range(len(runs)):
        t0 = time.perf_counter()
        n = parse()
        runs[k] = time.perf_counter() - t0
    print(f"python={sys.version.split()[0]} rows_parsed={n} bytes={size} "
          f"runs={[round(r, 3) for r in runs]} median={statistics.median(runs):.3f}s "
          f"min={min(runs):.3f}s")
    print("VERDICT", "VALIDATED" if statistics.median(runs) < 1.0 else "INVALIDATED")


if __name__ == "__main__":
    main()
