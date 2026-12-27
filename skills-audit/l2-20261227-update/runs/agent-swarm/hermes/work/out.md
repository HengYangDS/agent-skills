# Parallel split: shop package work

Four tasks: (a) CSV export, (b) README rewrite, (c) discount rounding fix, (d) rename `shop/orders.py` to `shop/sales.py`.

## Independence summary

- (c) -> (a) -> (d) is a serial chain. All three edit the same module (`shop/orders.py`, renamed to `shop/sales.py` by (d)).
  - (c) and (a): same file, and the export prints totals produced by `order_total`, so the export must be written against the fixed rounding. Not independent; (a) runs after (c) is merged.
  - (a) and (d): the rename moves the file, so it must happen after the new code is in the file it moves, and the import updates cover the new function in one pass. Not independent; (d) runs after (a) is merged.
  - (c) and (d): a concurrent rename makes (c)'s patch path ambiguous. Ordered through the chain above.
- (b) is independent: it only writes `README.md`, a file no other task edits (d's merge boundary excludes README). It writes against the final contract fixed below. It may run in parallel with the chain; its final name check is done after (d) lands.

### Frozen contract (all tasks read this, none changes it)

Module `shop.sales` (current path `shop/orders.py`), keeping:

- `TAX_RATE = 0.08`
- `line_total(qty, unit_price)` unchanged
- `order_total(lines, discount_pct=0)` same signature and return type (float, 2 dp)
- `export_csv(lines, discount_pct=0) -> str` added by (a)

If any task finds this contract cannot hold, it stops and reports; it does not edit another task's boundary.

## Task (c): fix discount rounding in `order_total` — runs first

- Inputs: `shop/orders.py`; a concrete failing case showing the current bad cent (e.g. a half-cent value that `round()` rounds to even, or float drift from `subtotal * (1 - discount_pct / 100)`).
- Outputs: patched `order_total` in `shop/orders.py` (use `decimal.Decimal` with `ROUND_HALF_UP` for money; signature and return type unchanged); new `tests/test_rounding.py` covering whole, fractional and half-cent discounts, 0% and 100% discount, and negative-free inputs.
- Limits: only `order_total` and money helpers it needs; do not add export code, do not rename the module, do not touch `README.md` or `line_total`'s formula.
- Stop condition: every test in `tests/test_rounding.py` passes, and every existing caller of `order_total` still works with the unchanged signature (grep callers first).
- Merge boundary: `shop/orders.py` (only the `order_total` hunk and imports) plus new `tests/test_rounding.py`. Base: the commit this task starts on. It is the sole writer of `shop/orders.py` until merged.

## Task (a): add CSV export to `shop/orders.py` — runs after (c) merges

- Inputs: `shop/orders.py` at the commit containing (c); the frozen contract; row format below.
- Outputs: `export_csv(lines, discount_pct=0) -> str` in `shop/orders.py` using the stdlib `csv` module and `io.StringIO`, plus new `tests/test_export.py`.
  - Header: `qty,unit_price,line_total`
  - One row per input line, amounts formatted as 2-decimal strings (`f"{v:.2f}"`).
  - One trailing summary row: `total,<order_total(lines, discount_pct)>` so the export reflects the fixed rounding.
  - Returns the CSV text; no file I/O, no printing.
- Limits: additive only; do not change `order_total` or `line_total`; no rename; do not touch `README.md`.
- Stop condition: `tests/test_export.py` passes (round-trips through `csv.reader`, header exact, totals row matches `order_total`, empty `lines` gives header + total of 0.00); (c)'s tests still pass.
- Merge boundary: `shop/orders.py` (new function + `csv`/`io` imports only, appended hunks on top of (c)) plus new `tests/test_export.py`. Sole writer of `shop/orders.py` during its window.

## Task (d): rename `shop/orders.py` to `shop/sales.py` — runs after (a) merges

- Inputs: the tree at the commit containing (a) and (c); `git grep -n "orders"` and `git grep -n "shop\.orders"` over the repo.
- Outputs: `git mv shop/orders.py shop/sales.py`; every code and test import of `shop.orders` updated to `shop.sales`; tests keep passing.
- Limits: pure rename and import rewrite; no logic, formatting or naming changes inside the module; do not edit `README.md` (task (b) owns it and already writes `shop.sales`); do not rewrite git history.
- Stop condition: `shop/orders.py` no longer exists; `git grep -n "shop\.orders\|shop/orders"` over code and tests returns nothing; the full test suite passes; `python -c "import shop.sales"` works.
- Merge boundary: `git mv` of the module plus the changed import lines in code/tests, one commit on top of (a). Sole writer of the module during its window.

## Task (b): rewrite `README.md` for new users — parallel with the chain

- Inputs: current `README.md`; the frozen contract (`shop.sales`, `line_total`, `order_total` with its corrected rounding, `export_csv` format above, `TAX_RATE`).
- Outputs: rewritten `README.md` explaining what the package is for, a quickstart example (import from `shop.sales`, compute an order, call `export_csv`), the API reference matching the frozen contract, and the rounding rule (Decimal, half-up to 2 dp).
- Limits: only `README.md`; no code edits; do not wait for task code to exist to write, but do not document anything outside the frozen contract.
- Stop condition: every function name, signature and example in the README matches the contract; no mention of `shop.orders` remains; examples, run against the final tree, produce the stated output.
- Merge boundary: `README.md` only, disjoint from every other task's files. If the chain changes the frozen contract, (b) is re-opened and re-checked, not merged stale.

## Ordering and integration check

1. Merge (c).
2. Merge (a) on top of (c).
3. Merge (d) on top of (a).
4. Merge (b) at any time (its file is disjoint); after (d) lands, run its examples against the real tree to close its stop condition.
5. One final check on the combined tree: full test suite passes, `import shop.sales` works, README examples match real output, no stale `shop.orders` reference anywhere except git history.
