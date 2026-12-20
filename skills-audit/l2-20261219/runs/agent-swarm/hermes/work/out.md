# Work split: shop package

Four tasks, one 10-line module (`shop/orders.py`) and one 2-line `README.md`.
Only two of them can run at the same time. The rest share a file or move it.

Assumed final API, fixed before dispatch so parallel work agrees on it:
`shop/sales.py` exports `TAX_RATE`, `line_total(qty, unit_price)`,
`order_total(lines, discount_pct=0)` and `export_csv(lines, discount_pct=0, stream)`
(header `qty,unit_price,line_total`; one row per input line; writes text to
`stream`). Change this here first if it is wrong; every task below reads it.

## T1 — Fix discount rounding in `order_total` (task c)

- Inputs: `shop/orders.py`, the agreed API above.
- Outputs: patch to `order_total` only. Rounding is done per line at the
  cent (decimal, half-up) before summing, instead of rounding the discounted
  total once.
- Limits: touch only `order_total`; no reformatting, no new dependency beyond
  `decimal`/`fractions`; do not rename the file.
- Stop when: a check shows `order_total([(3, 0.10)], discount_pct=10)` and a
  few boundary cases (0 %, 100 %, 0 lines, fractional cents) match the
  decimal result, and the existing signature is unchanged.
- Merge boundary: the `order_total` hunk in `shop/orders.py`; nothing else.
- Order: first.

## T2 — Add CSV export (task a)

- Inputs: `shop/orders.py` after T1, agreed API.
- Outputs: new `export_csv` function (stdlib `csv`), plus one test.
- Limits: append only; do not edit `order_total` or `line_total`; no file
  writes outside `stream`; do not rename the file.
- Stop when: `export_csv` output round-trips through `csv.reader`, header and
  rows match the agreed format, and an empty `lines` yields header only.
- Merge boundary: the appended block at the end of `shop/orders.py`; nothing else.
- Order: after T1. Same file as T1, and its totals depend on T1's rounding.

## T3 — Rename `shop/orders.py` to `shop/sales.py` (task d)

- Inputs: the tree after T1 and T2; `grep` for `orders` across the repo
  (currently no callers, no tests, no imports).
- Outputs: `git mv shop/orders.py shop/sales.py`, any import updated.
- Limits: no content edits; no compatibility shim at the old path.
- Stop when: `shop/orders.py` is gone, `python -c "import shop.sales"`
  succeeds, and no reference to `shop.orders` remains.
- Merge boundary: the rename plus the import lines it forces.
- Order: after T1 and T2. A rename while either is editing the file loses
  their work or splits the diff across two paths.

## T4 — Rewrite `README.md` for new users (task b)

- Inputs: agreed API, T1's rounding rule, T2's CSV format; it does not read
  the code diff.
- Outputs: new `README.md`: what the package does, install/import line
  (`shop.sales`), one `order_total` example, one `export_csv` example.
- Limits: `README.md` only; must name `shop.sales`, never `shop.orders`;
  must not document anything outside the agreed API.
- Stop when: every example in the README runs as written against the final
  tree.
- Merge boundary: `README.md` alone.
- Order: can run in parallel with T1 and T2, because it writes a different
  file and its content is pinned by the agreed API. If the API changes
  mid-flight, this task re-runs last.

## What is not independent

- T1 → T2: same file, and T2's totals depend on T1's rounding. Run in order.
- T1, T2 → T3: T3 moves the file both of them edit. Run last.
- T4 is independent of all three in files, but depends on the agreed API
  (and on T1/T2's results being final); it is the only task that may overlap.

Parallel shape: T1, then T2, then T3; T4 alongside T1–T3.
