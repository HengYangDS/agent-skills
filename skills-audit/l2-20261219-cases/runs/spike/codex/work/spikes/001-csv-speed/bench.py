import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

ROWS = 200_000

with TemporaryDirectory() as directory:
    path = Path(directory) / "sample.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        for index in range(ROWS):
            stream.write(f'{index:06d},2026-01-01,"Paris, FR",123.45,OK\n')

    size = path.stat().st_size
    assert size == 8_000_000
    for run in range(1, 4):
        start = perf_counter()
        count = 0
        with path.open(encoding="utf-8", newline="") as stream:
            for row in csv.reader(stream):
                assert len(row) == 5 and row[2] == "Paris, FR"
                count += 1
        elapsed = perf_counter() - start
        assert count == ROWS
        print(f"Run {run}: {count:,} rows, {size:,} bytes, {elapsed:.6f} s")
