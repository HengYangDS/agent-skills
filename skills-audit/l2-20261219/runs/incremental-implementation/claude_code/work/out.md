# CSV export: slice log

Test command, run from the work directory (the project has no pytest config, so the project root goes on the path here):

```sh
pytest -q -p no:cacheprovider -o pythonpath=.
```

The directory is not a git repository, so no slice was committed. Each slice was checked by running the tests.

## Slice 0: baseline

- Change: none.
- Result: 1 passed (`tests/test_orders.py`).

## Slice 1: `export_csv(orders, path)` in `shop/export.py`

- Change: new `shop/export.py`. It uses the standard library's `csv.DictWriter`: the header comes from the first order's keys, there is one row per order, and values are quoted when needed. An empty list writes an empty file. New `tests/test_export.py` covers header and rows, empty input, and a value that contains a comma.
- First run: 2 failed, 2 passed. The bug was in the tests. `read_text()` turns the `\r\n` line endings that `csv` writes into `\n`, so the tests now read with `read_text(newline="")`.
- Second run: 4 passed. `shop/cli.py` was not touched.

## Slice 2: `--export PATH` flag in `shop/cli.py`

- Change: `main(argv)` now parses `argv[1:]` with `argparse`. Without the flag the CLI behaves as before and prints `1000`. With `--export PATH` it also writes the order lines to `PATH` as `qty,price` rows through `export_csv`. New `tests/test_cli.py` covers both cases.
- Run: 6 passed.
- Manual check: `python3 -m shop.cli --export <tmp>/o.csv` printed `1000` and wrote `qty,price\r\n2,500\r\n`. `python3 -m shop.cli` printed `1000`.

## Not done

- The CLI still exports only its one hardcoded order line `(2, 500)`, because nothing else reads orders yet.
- No other flags were added (delimiter, field selection, a stdout target).
