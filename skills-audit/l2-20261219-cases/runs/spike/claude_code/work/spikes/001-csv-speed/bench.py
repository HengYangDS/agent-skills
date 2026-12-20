"""Spike: can single-threaded stdlib csv parse a 200k-row (~8 MB) CSV in < 1 s?"""
import csv
import io
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "sample.csv")
ROWS = 200_000
COLS = 4


def generate(path: str) -> None:
    rng = random.Random(0)
    words = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([f"col{i}" for i in range(COLS)])
        for i in range(ROWS):
            w.writerow([str(i), f"{rng.random():.4f}", words[i % 8], "note, with comma", 'ok'])


def parse(path: str) -> int:
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.reader(f)
        next(r)
        return sum(1 for _ in r)


def main() -> int:
    generate(CSV_PATH)
    size = os.path.getsize(CSV_PATH)
    times = []
    rows = 0
    for _ in range(3):
        t0 = time.perf_counter()
        rows = parse(CSV_PATH)
        times.append(time.perf_counter() - t0)
    print(f"file={CSV_PATH} bytes={size} ({size / 1e6:.2f} MB) data_rows={rows}")
    print("parse_seconds=" + " ".join(f"{t:.4f}" for t in times))
    print(f"min={min(times):.4f} median={sorted(times)[1]:.4f}")

    # Stress: quoted field with embedded newline, comma and unicode still parses exactly.
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["a", "b"])
    w.writerow(["line1\nline2", '中文, "quoted"'])
    edge_rows = list(csv.reader(io.StringIO(buf.getvalue())))
    assert edge_rows == [["a", "b"], ["line1\nline2", '中文, "quoted"']], edge_rows
    print(f"edge_ok rows={len(edge_rows)}")

    ok = min(times) < 1.0 and rows == ROWS
    print("under_1s=" + str(ok))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
