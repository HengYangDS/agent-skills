# Slice log: CSV export

## Slice 1 — `export_csv(orders, path)` in `shop/export.py`

- Added `shop/export.py`: writes orders to `path` with stdlib `csv`. Dict rows write their keys as header; tuple rows (`(quantity, price)`, the shape `orders.py` already uses) write a `quantity,price` header; empty input writes an empty file.
- Added `tests/test_export.py` covering tuples, dicts and empty input.
- Verified: `PYTHONPATH=. pytest -q` → 4 passed (1 pre-existing + 3 new).
- No git repo here, so slices are logged rather than committed.

## Slice 2 — `--export PATH` in `shop/cli.py`

- `main(argv)` now parses `--export PATH` with `argparse`; when given, it writes the existing order `[(2, 500)]` via `export_csv`. Printing the total is unchanged.
- Added `tests/test_cli.py`: default run prints `1000`; `--export` prints `1000` and writes `quantity,price` / `2,500`.
- First run failed because `Path.read_text()` normalises `\r\n` to `\n`; fixed the test expectation, not the writer.
- Verified: `PYTHONPATH=. pytest -q` → 6 passed. Smoke check of `python3 -m shop.cli --export` wrote the CSV (CRLF per `csv.writer`, read-back normalised) and printed `1000`.
- Note: `pytest` needs `PYTHONPATH=.` here, since the repo is not installed as a package.

