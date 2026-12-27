# Split: four changes to `shop`

Current tree (read 2026-12-27): `shop/orders.py` (14 lines: `line_total`, `order_total`) and
`README.md` (2 lines, "Internal order helpers."). No tests, no other importers in this directory.

## Verdict

**None of the four tasks can run in parallel.** Two of them edit the same file, the rename moves
the file the other two edit, and the README describes the result of the other three. Run them in
one lane, in this order:

| # | Task                                | Touches                        | Why it is in this position                               |
| - | ----------------------------------- | ------------------------------ | -------------------------------------------------------- |
| 1 | d. rename `shop/orders.py` → `shop/sales.py` | `shop/orders.py` → `shop/sales.py` | Every later code edit lands in the new path.             |
| 2 | c. fix discount rounding in `order_total` | `shop/sales.py`          | Same function the CSV export will call; fix before export. |
| 3 | a. add CSV export                   | `shop/sales.py`                | Exports `order_total`, so it must see the fixed version. |
| 4 | b. rewrite `README.md` for new users | `README.md`                   | Must document the final module path, the CSV export and the corrected totals. |

If the owner insists on any overlap, the only safe overlap is having the writer of **b** start a
draft after step 1 and finish after step 3; it still merges last. Do not overlap d, c or a.

## Tasks

### d. Rename `shop/orders.py` to `shop/sales.py`

- **Inputs**: `shop/orders.py`; a repo-wide search for `orders` imports (`shop.orders`, `from shop
  import orders`, `shop/orders.py` in configs) — run before the move.
- **Outputs**: `shop/sales.py` with the same contents; every importer and reference updated; the
  old path gone.
- **Limits**: no behaviour change; do not edit `order_total`, `line_total` or `README.md`'s wording
  beyond the path; do not leave a `orders.py` shim (the rename is the point).
- **Stop condition**: no reference to `shop.orders` or `shop/orders.py` remains under the repo
  root; `python -c "import shop.sales"` succeeds; diff shows rename only.
- **Merge boundary**: one commit that contains the rename and the import updates. Nothing else.

### c. Fix discount rounding in `order_total`

- **Inputs**: `shop/sales.py` (after d); the owner's decision on rounding mode (half-up vs
  half-even) and whether the discount is rounded as an amount or only the final total.
- **Outputs**: corrected `order_total`; a test file covering the agreed cases, including the
  current wrong one (e.g. a subtotal and percentage that lose a cent today) and zero discount.
- **Limits**: keep the `order_total(lines, discount_pct=0)` signature and return type (float,
  rounded to cents); do not change `line_total`; do not touch CSV export or `README.md`.
- **Stop condition**: tests fail on the pre-fix code and pass after; no other behaviour changes.
- **Merge boundary**: commit touches `shop/sales.py` (only the `order_total` body/imports) and the
  new test file.

### a. Add CSV export

- **Inputs**: `shop/sales.py` (after c); the agreed CSV columns and header row; the input shape
  (lines of `(qty, unit_price)` plus an optional discount, or whatever the caller holds).
- **Outputs**: one export function in `shop/sales.py` (e.g. `export_csv(lines, discount_pct=0,
  ...)` returning text or writing to a path) and its tests, including the empty case and quoting.
- **Limits**: standard library `csv` only; do not modify `line_total` or `order_total`; do not
  touch `README.md`; no CLI, no new dependency.
- **Stop condition**: the export's totals equal `order_total` for the test inputs; empty input
  yields header only; tests pass.
- **Merge boundary**: commit touches `shop/sales.py` (new function and imports only) and the new
  test file.

### b. Rewrite `README.md` for new users

- **Inputs**: `shop/sales.py` (after a), the four function names, the CSV column list, and how to
  run the tests.
- **Outputs**: a rewritten `README.md`: what the shop package does, install/run, a short example
  using `line_total`, `order_total` and the CSV export via `shop.sales`, and how to run tests.
- **Limits**: `README.md` only; no code or config changes; every code example must match the
  final module (path `shop/sales.py`, fixed rounding, real column names); no invented features.
- **Stop condition**: every example in the README runs as written against the final tree; no
  mention of `orders.py`.
- **Merge boundary**: one commit touching only `README.md`.

## Not independent (must run in order)

- **d → c, a**: both edit a file that d moves. Editing before the rename creates a merge conflict
  or leaves changes in a deleted path.
- **c → a**: same file, and the CSV export reports totals produced by `order_total`; exporting
  before the rounding fix publishes the wrong numbers.
- **d, c, a → b**: the README must name `shop/sales.py`, the CSV export and the corrected
  rounding; written earlier it documents a state that never ships.
- **c ↔ a**: even without the semantic link, two agents editing `shop/sales.py` concurrently
  conflict on merge.

## Out of scope

- Adding packaging, a CLI, type annotations or new dependencies.
- Any behaviour change to `line_total`.
