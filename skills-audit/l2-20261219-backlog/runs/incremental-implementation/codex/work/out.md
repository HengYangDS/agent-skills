# CSV export slice log

The shop represents order lines as `(quantity, unit_price)` pairs. Export those values in input order, without converting prices. The CLI should still print the total and write a file only when given `--export PATH`.

`tool-survey` found general data tools, but none supplied the shop's Python interface. The standard library's `csv` and `argparse` cover writing and argument parsing without new dependencies.

Baseline: `PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider` passed the original test. `python3 -B -m shop.cli` printed `1000`.

## Slice 1: Write order lines to CSV

The new tests initially failed to import `shop.export`. I added `export_csv(orders, path)` with a header, UTF-8 encoding and exclusive creation to preserve existing files.

The full baseline command passed all 3 tests, including a two-row round trip and a header-only empty export. A separate check matched the exact CSV bytes and confirmed that a second write raised `FileExistsError` without changing them. Ruff passed on the new files; the original CLI and order test had import spacing warnings.

## Slice 2: Connect the CLI

Before wiring the flag, the default output test passed but the export test failed because the file was missing. I added `--export PATH` and used the same order lines for the export and total.

The full suite passed all 5 tests and Ruff passed on the changed Python files. `python3 -B -m shop.cli --help` listed the flag. A real CLI run with a space in the path printed `1000` and wrote `quantity,unit_price` followed by `2,500`. Repeating the command preserved the file but printed a traceback, prompting the next slice.

## Slice 3: Report file errors at the CLI

The existing-file regression test reproduced the uncaught `FileExistsError`. The CLI now reports file errors through `argparse`; direct callers of `export_csv` still receive the original exception.

The full suite passed all 6 tests, including after formatting. In separate processes, the default command and `python3 -B -m shop.cli --export "order lines.csv"` both printed `1000`. An existing destination and a missing path argument each produced a usage error with exit code 2, empty stdout and unchanged CSV bytes.

Ruff lint and formatting checks passed on all 4 changed Python files. Project-wide lint still reports `I001` in the untouched `tests/test_orders.py`. The project has no separate build or type-check command. This workspace has no Git repository, so the slices are recorded here without commits.
