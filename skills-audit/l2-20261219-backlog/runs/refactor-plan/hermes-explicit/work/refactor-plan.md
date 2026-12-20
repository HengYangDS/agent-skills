# Refactor Plan: pricing module extraction and CLI/lib split

Scope: `shop/orders.py` (12 lines) and `tests/test_orders.py` (4 lines). No packaging
file, no `__init__.py`, no VCS in this directory (checked 2026-12-19).

## Current State

- `shop/orders.py` holds everything: `TAX_RATE`, `line_total`, `order_total`, and
  `main(argv)`. Discount math lives inline in `order_total`:
  `discounted = subtotal * (1 - discount_pct / 100)`, then tax and `round(..., 2)`.
- `main(argv)` is a print stub: it ignores `argv` and always prints
  `order_total([(2, 500)], 10)` → `972.0`.
- The only consumer is `tests/test_orders.py`, which imports `order_total` from
  `shop.orders` and asserts one case (10% discount → 972.0).
- `shop/` and `tests/` are namespace packages. `python3 -m pytest -q` from the work
  dir fails to import `shop`; it passes with `PYTHONPATH=.`. Python 3.9.6.

## Target State

- `shop/pricing.py`: owns `TAX_RATE`, `line_total`, and `discount(subtotal, discount_pct)`
  — the single home of the discount arithmetic. Pure functions, no I/O, no `print`.
- `shop/orders.py`: keeps `order_total` as the composer (subtotal → `pricing.discount`
  → tax → round). No discount arithmetic left in it, no `main`.
- `shop/cli.py`: owns `main(argv)` and the `__main__` guard; the library modules never
  print. Optional `shop/__main__.py` re-exporting `main` so `python3 -m shop` works.
- Observable behavior is unchanged: `order_total([(2, 500)], 10) == 972.0` and
  `python3 -m shop.cli` prints `972.0`.

## Affected Files

| File | Change Type | Dependencies |
|------|-------------|--------------|
| `shop/pricing.py` | create | blocks `shop/orders.py` change, `tests/test_pricing.py` |
| `shop/orders.py` | modify (drop inline discount, import from pricing; remove `main`) | blocked by `shop/pricing.py`; blocks `shop/cli.py`, `tests/test_orders.py` |
| `shop/cli.py` | create | blocked by `shop/orders.py` (imports `order_total`) |
| `shop/__main__.py` | create (optional, one line) | blocked by `shop/cli.py` |
| `tests/test_pricing.py` | create | blocked by `shop/pricing.py` |
| `tests/test_orders.py` | modify (pin behavior, keep import path) | blocked by `shop/orders.py` |
| `tests/test_cli.py` | create | blocked by `shop/cli.py` |

## Execution Plan

No source edits before this plan is confirmed. Because there is no git repo, first
copy the tree (`cp -R shop tests /path/to/backup/`) so every phase is reversible.

#### Phase 1: Pin current behavior

- [ ] Step 1.1: Run the baseline: `PYTHONPATH=. python3 -m pytest -q` (expect 1 passed)
  and `PYTHONPATH=. python3 -c "from shop.orders import main; main([])"` (expect `972.0`).
- [ ] Step 1.2: Extend `tests/test_orders.py` with characterization cases before moving
  code: zero discount `order_total([(2, 500)]) == 1080.0`; a value that exercises
  rounding, e.g. `order_total([(1, 19.99)], 0) == round(19.99 * 1.08, 2)`; empty lines
  → `0.0`. Assert against literal numbers, not recomputed expressions.
- [ ] Verify: all tests pass on untouched implementation.

#### Phase 2: Extract `shop/pricing.py`

- [ ] Step 2.1: Create `shop/pricing.py` with `TAX_RATE`, `line_total`, and
  `discount(subtotal, discount_pct)` returning `subtotal * (1 - discount_pct / 100)`
  with the exact same expression order as today.
- [ ] Step 2.2: In `shop/orders.py`, import `discount` (and `TAX_RATE`, `line_total` if
  moved) from `shop.pricing`; `order_total` becomes
  `round(discount(subtotal, discount_pct) * (1 + TAX_RATE), 2)`.
- [ ] Step 2.3: Add `tests/test_pricing.py`: `discount(1000, 10) == 900.0`,
  `discount(1000, 0) == 1000.0`, and one rounding-boundary value compared to the
  literal the old code produced.
- [ ] Verify: `PYTHONPATH=. python3 -m pytest -q` → all pass, existing 972.0 unchanged.

#### Phase 3: Split the CLI

- [ ] Step 3.1: Create `shop/cli.py` with `main(argv)` moved verbatim from
  `shop/orders.py` (same signature, still ignoring `argv`) plus
  `if __name__ == "__main__": main(sys.argv[1:])`.
- [ ] Step 3.2: Remove `main` from `shop/orders.py`.
- [ ] Step 3.3 (optional, one line): create `shop/__main__.py` with
  `from shop.cli import main` and a `__main__` guard.
- [ ] Step 3.4: Add `tests/test_cli.py`: run `python3 -m shop.cli` via `subprocess`
  with `PYTHONPATH=.` and assert stdout is `972.0\n`.
- [ ] Verify: tests pass; `PYTHONPATH=. python3 -m shop.cli` prints `972.0`;
  `PYTHONPATH=. python3 -c "import shop.orders"` prints nothing.

#### Phase 4: Cleanup and final validation

- [ ] Step 4.1: Confirm `shop/orders.py` contains no discount arithmetic and no `main`;
  confirm `shop/pricing.py` and `shop/orders.py` import nothing that prints.
- [ ] Step 4.2: Final run: `PYTHONPATH=. python3 -m pytest -q` and the two CLI commands above.
- [ ] Out of scope (state, do not do): adding `pyproject.toml`/`__init__.py` packaging,
  argument parsing, input validation for `discount_pct`, switching to `Decimal`.

## Rollback Plan

If a phase fails:
1. Restore the backed-up `shop/` and `tests/` from the Phase-0 copy (no VCS available).
2. If only the CLI split regressed, move `main` back into `shop/orders.py` and delete
   `shop/cli.py`; Phase 2 output stays valid.
3. If pricing values drift, revert `shop/orders.py` to inline math first, then fix
   `pricing.py` against the Phase 1 characterization tests.

## Risks

- **Float rounding drift**: regrouping `(subtotal * (1 - pct/100)) * (1 + TAX_RATE)`
  changes results at 2-decimal boundaries. Mitigation: keep the exact operation order
  and the Phase 1 literal assertions.
- **Import path is fragile without packaging** (namespace packages; pytest needs
  `PYTHONPATH=.`): any new module must stay under `shop/`; do not rename the package
  or claim bare `pytest` works.
- **`main` removal may break an external importer** (`from shop.orders import main`);
  only the test file is present here, external callers unverified. Mitigation: one-line
  re-export in `orders.py` only if such a caller exists.
- **Contract drift while moving code**: `discount_pct` validation (negative / >100)
  and `argv` handling stay as they are; adding them is a separate change.
