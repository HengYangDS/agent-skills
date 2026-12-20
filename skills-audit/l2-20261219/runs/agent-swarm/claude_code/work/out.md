# Work split: shop CSV export, README, rounding fix, module rename

## Verdict

Only two lanes can run in parallel. Tasks (a), (c) and (d) all change the same 8-line file, `shop/orders.py`, so
they are not independent: one lane runs them in a fixed order, one commit each. Task (b), the README, is the only
task that runs beside them, and it merges last.

| Lane | Tasks, in order       | Runs in parallel with | Merges              |
| ---- | --------------------- | --------------------- | ------------------- |
| 1    | (d) → (c) → (a)       | lane 2                | first               |
| 2    | (b) draft, then final | lane 1                | after lane 1 merges |

## Why (a), (c) and (d) must run in order

- **(d) before (c) and (a).** A rename and an edit of one file in parallel branches merge as a modify/delete
  conflict when Git's rename detection fails, and on an 8-line file the CSV function alone can push similarity
  below Git's 50% threshold. Renaming first, as a content-free commit, lets every later task write against the
  final path `shop/sales.py` and the final import `shop.sales`.
- **(c) before (a).** Both edit `shop/sales.py` and both add an import at its top, which is a textual conflict if
  they run in parallel. More importantly, the CSV export writes money values, so it must use the rounding rule
  that (c) fixes: today `line_total(3, 10.05)` returns `30.150000000000002`, and a CSV written before the fix
  would either print that or invent its own rounding.
- **(b) is independent in its drafting only.** The README must name the final module and the CSV function, which
  exist only after lane 1. Lane 2 drafts against the interface contract below and is checked against the merged
  code before it merges.

## Preconditions (primary task, before any lane starts)

The working directory is not a Git repository. The primary task, not a lane, runs `git init`, commits the current
tree as the baseline, and creates one worktree per lane. Lanes do not create, move or delete refs or worktrees;
the primary task merges them.

## Interface contract (fixed before lanes start)

- Module path after (d): `shop/sales.py`, imported as `from shop.sales import ...`.
- Existing functions keep their names and signatures: `line_total(qty, unit_price)`,
  `order_total(lines, discount_pct=0)`; `lines` is an iterable of `(qty, unit_price)` pairs; both return `float`.
- Rounding rule after (c): money is rounded to 2 decimal places, half up, computed in `decimal.Decimal`.
  Assumption: half up is the intended commercial rule. If the owner wants banker's rounding instead, change this
  line before lane 1 reaches (c).
- New function after (a): `export_csv(lines, file)`, which writes to an open text file object `file` a header row
  `qty,unit_price,line_total` and one row per line, `line_total` rounded by the rule above. Assumption: these are
  the wanted columns; the request does not name any. Change them here, before (a) starts, not inside the lane.

## Lane 1, step 1: (d) rename `shop/orders.py` to `shop/sales.py`

- **Inputs:** baseline commit; `shop/orders.py`.
- **Outputs:** one commit containing only `git mv shop/orders.py shop/sales.py`; content unchanged.
- **Limits:** no edits to the file's content; no compatibility module `shop/orders.py` left behind. Nothing in this
  tree imports `shop.orders` (searched the whole working directory; no matches). If code outside this tree
  imports it, the owner decides whether to keep a one-line re-export; the lane does not add one on its own.
- **Stop condition:** `git show --stat HEAD` lists one rename at 100% similarity and nothing else;
  `python3 -c "import shop.sales"` exits 0 from the repository root.
- **Merge boundary:** the path `shop/orders.py` → `shop/sales.py`. No other file.

## Lane 1, step 2: (c) fix discount rounding in `order_total`

- **Inputs:** step 1's commit; `shop/sales.py`; the rounding rule in the contract.
- **The bug, reproduced:** `order_total([(1, 20.10)], 5)` returns `19.09`; the exact value is 20.10 × 0.95 =
  19.095, which rounds half up to `19.10`. The cause is binary floating point: `20.1 * 0.95` is stored as
  19.0949999999999988…, and `round()` then rounds it down.
- **Outputs:** one commit that changes the body of `order_total` (and `line_total` only if the fix needs a shared
  rounding step) to compute in `Decimal` from `str(value)` and quantize with `ROUND_HALF_UP`, returning `float`;
  adds `from decimal import Decimal, ROUND_HALF_UP`; adds `tests/test_order_total.py`.
- **Limits:** signatures and the `float` return type stay as they are; `TAX_RATE` is defined but unused, and stays
  untouched (out of scope); no other function changes.
- **Stop condition:** `python3 -m pytest tests/test_order_total.py` passes, and the test asserts at least
  `order_total([(1, 20.10)], 5) == 19.10`, `order_total([(1, 2.675)]) == 2.68` (returns `2.67` today), and an
  unchanged case such as `order_total([(3, 10.05)]) == 30.15`.
- **Merge boundary:** in `shop/sales.py`, the import line and the bodies of `order_total`/`line_total`;
  `tests/test_order_total.py`.

## Lane 1, step 3: (a) add CSV export

- **Inputs:** step 2's commit; `shop/sales.py`; the `export_csv` contract.
- **Outputs:** one commit that appends `export_csv` to the end of `shop/sales.py` using the standard library `csv`
  module and the rounding from step 2, adds `import csv`, and adds `tests/test_csv_export.py`.
- **Limits:** no new dependency; no change to existing functions; no file opening, path handling, or extra
  options (delimiter, encoding, totals row) beyond the contract.
- **Stop condition:** `python3 -m pytest tests/` passes (both test files), and the CSV test writes to an
  `io.StringIO` and compares the whole output by equality, for example lines `[(3, 10.05)]` give
  `qty,unit_price,line_total\r\n3,10.05,30.15\r\n` (the `csv` module's default line ending).
- **Merge boundary:** in `shop/sales.py`, the `import csv` line and the appended function;
  `tests/test_csv_export.py`.

## Lane 2: (b) rewrite `README.md` for new users

- **Inputs:** current `README.md` (3 lines); the interface contract above; after lane 1 merges, the merged
  `shop/sales.py`.
- **Outputs:** one commit changing only `README.md`: what the package does, how to import it
  (`from shop.sales import ...`), a short runnable example of `order_total` and `export_csv`, how to run the tests
  (`python3 -m pytest`).
- **Limits:** documents only what exists in the merged code; no install or packaging instructions (the tree has no
  `pyproject.toml` or `setup.py`); no edits to any other file.
- **Stop condition:** after lane 1 has merged, every module, function and argument the README names exists in
  `shop/sales.py`, and its example, pasted into `python3` from the repository root, runs and prints what the README
  says it prints.
- **Merge boundary:** `README.md` only. It merges after lane 1, so its check runs against the real code.

## Merge order

1. Lane 1 commits (d), (c), (a), in that order; the primary task merges lane 1 once step 3's stop condition holds.
2. Lane 2 rebases onto the merged lane 1, runs its stop condition, and the primary task merges it.

The four merge boundaries are disjoint by file or by region, so neither merge can conflict if this order holds.

## Failure handling

If a lane fails or its agent stops, its last commit in its worktree is the recorded state; the primary task
finishes the task itself from that commit rather than starting an equivalent agent. A lane that cannot meet its
stop condition reports what failed and changes nothing outside its merge boundary.
