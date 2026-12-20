# Parallel split: shop CSV export, README, rounding fix, module rename

## Facts this split rests on

Read on 2026-12-19 in this working directory (`work/`):

- The tree is three files: `README.md` (3 lines), `shop/orders.py` (8 lines), and no tests. It is not a Git repository, so there is no three-way merge; two agents editing one file in parallel would overwrite each other.
- `shop/orders.py` holds `TAX_RATE`, `line_total(qty, unit_price)` and `order_total(lines, discount_pct=0)`, which returns `round(subtotal * (1 - discount_pct / 100), 2)` on binary floats. `shop/` has no `__init__.py`; `import shop.sales` still works as a namespace package (checked on a scratch copy with Python 3.9.6, then deleted).
- Nothing in the tree references `orders` by name. Callers outside this tree are unknown.
- Measured on the scratch copy, current output against half-up rounding to the cent computed in `Decimal`:

| `lines`        | `discount_pct` | now   | expected |
| -------------- | -------------- | ----- | -------- |
| `[(1, 2.675)]` | 0              | 2.67  | 2.68     |
| `[(1, 1.005)]` | 0              | 1.0   | 1.01     |
| `[(1, 4.35)]`  | 50             | 2.17  | 2.18     |
| `[(1, 10.05)]` | 50             | 5.03  | 5.03     |
| `[(1, 19.99)]` | 15             | 16.99 | 16.99    |
| `[(3, 0.35)]`  | 0              | 1.05  | 1.05     |

## Assumptions (each lane stops if its own one is wrong)

- A1, rounding rule: amounts round half-up to the cent, computed in `Decimal`; `order_total` keeps returning a `float`. If the owner wants banker's rounding or per-line rounding, only the expected column and the rounding mode change.
- A2, CSV contract (frozen now so the README can be written in parallel): `write_csv(lines, fileobj)` in `shop/sales.py` writes the header `qty,unit_price,line_total` and one row per `(qty, unit_price)`, with `line_total` rounded by the same helper as `order_total` and printed with two decimals (`1.05`, `2.00`). It uses the standard `csv` module and returns `None`.
- A3, rename: no compatibility shim at `shop/orders.py`. If an outside caller still imports `shop.orders`, a one-line re-export is the fix, added only on request.

## Dependencies: what is NOT independent

- **d must run first.** It moves the file that a and c edit; running it beside them loses their edits. Doing it first means every other lane targets the final path `shop/sales.py` and the README never names a path that is about to change.
- **c must merge before a starts.** Both edit `shop/sales.py` with no VCS merge, and a's `line_total` column reuses the rounding helper c introduces (A2), so a's expected values depend on c's rule.
- **b depends on a and d for its content** (the import path and the CSV call). It may draft in parallel against A2 and the final path, but it merges last, after its examples run against the merged code.
- Only b is independent of the code lane, and only while drafting.

Order: `d` → `c` → `a` → merge `b`, with `b` drafting from the start.

## Rules for every lane

- Work in a private copy of the tree under the scratch directory, never in `work/`. Deliver one unified diff (`diff -ruN`) plus the test output as the receipt at `$TMPDIR/swarm/<task>/`.
- Touch only the files listed for the lane. Standard library only, no new dependencies, no network.
- Light work only: no command over two minutes, no long-running shell, no polling.
- On a stop condition, return the receipt with what was found; do not widen scope or retry the same step.

## Tasks

### d: rename `shop/orders.py` to `shop/sales.py`

Owner: the primary task. It takes seconds and gates every other lane, so delegating it gains nothing.

- Inputs: `shop/orders.py` and its SHA-256 before the move.
- Outputs: `shop/sales.py` with the same SHA-256; `shop/orders.py` gone.
- Limits: content unchanged; no shim (A3); no other file touched.
- Stop condition: hashes match, `python3 -c "import shop.sales"` succeeds from `work/`, and a search of `work/` finds no `shop.orders` or `from orders`. Stop and ask if an outside caller of `shop.orders` turns up.
- Merge boundary: done in `work/` directly; it is the baseline that c, a and b copy.

### c: fix the discount rounding bug in `order_total`

Owner: agent C, started after d.

- Inputs: read-only copy of `work/` after d; the table above; A1.
- Outputs: a diff to `shop/sales.py` that adds one rounding helper and makes `order_total` use it; a new `tests/test_order_total.py` asserting all six rows of the table.
- Limits: `order_total`'s signature and `float` return type stay the same; `line_total` and `TAX_RATE` unchanged; files: `shop/sales.py`, `tests/test_order_total.py` only.
- Stop condition: `python3 -m unittest discover -s tests -t .` passes all six rows. Stop and report if any row cannot pass without changing the signature or return type, or if the code shows a rule other than A1 was intended.
- Merge boundary: the primary applies the diff with `patch -p1 --dry-run`, then for real, and reruns the tests in `work/`. a does not start until this passes.

### a: add CSV export

Owner: agent A, started after c is merged.

- Inputs: read-only copy of `work/` after c; A2.
- Outputs: a diff that appends `write_csv` to `shop/sales.py`; a new `tests/test_csv_export.py` writing to `io.StringIO` and asserting the exact text for two lines, one of them `(3, 0.35)` so the two-decimal rounding is covered.
- Limits: signature, header and format exactly as A2; `order_total`, `line_total` and c's helper unchanged; files: `shop/sales.py`, `tests/test_csv_export.py` only.
- Stop condition: the whole suite passes, c's tests included. Stop and report if A2 cannot hold as written, because b documents it.
- Merge boundary: as for c, then the whole suite again in `work/`.

### b: rewrite `README.md` for new users

Owner: agent B, started with d and drafting in parallel with c and a.

- Inputs: the final module path `shop.sales`; the public functions `line_total`, `order_total`, `write_csv`; A1 and A2. It does not read c's or a's work in progress.
- Outputs: a diff to `README.md` covering what the package does, requirements (Python 3, standard library only), one runnable example each for `order_total` with a discount and for `write_csv`, the rounding rule, and how to run the tests.
- Limits: `README.md` only; every example uses `shop.sales`; no claims beyond A1 and A2.
- Stop condition: the draft covers the list above and its examples, with their stated output, sit in the receipt as separate snippets the primary can run.
- Merge boundary: after a is merged, the primary runs each snippet from `work/` and compares output; on any mismatch the README goes back to B with the diff, otherwise the primary applies it.

## Out of scope

An order-total row in the CSV, using `TAX_RATE`, a compatibility shim, packaging, and Git setup.
