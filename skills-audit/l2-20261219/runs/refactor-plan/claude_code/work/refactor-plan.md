## Refactor Plan: Move discount logic into a pricing module and split the CLI from the library

### Current State

The work directory holds one package file and one test file (read 2026-12-19; not a git repository, no `pyproject.toml`, no `__init__.py`, so `shop` is an implicit namespace package):

- `shop/orders.py` (12 lines) is both library and CLI:
  - `TAX_RATE = 0.08`
  - `line_total(qty, unit_price)` returns `qty * unit_price`.
  - `order_total(lines, discount_pct=0)` sums line totals, applies the discount inline (`subtotal * (1 - discount_pct / 100)`), then rounds after tax: `round(discounted * (1 + TAX_RATE), 2)`.
  - `main(argv)` ignores `argv` and prints `order_total([(2, 500)], 10)`, i.e. `972.0`.
- `tests/test_orders.py` has one test: `order_total([(2, 500)], 10) == 972.0`.

Baseline measured before any change (Python 3.14.11; `python3 -m pytest` is unavailable because the brew `python3` has no pytest module):

- `env -C work PYTHONPATH=work PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider` → `1 passed`.
- Bare `pytest` from the work dir fails collection with `ModuleNotFoundError: No module named 'shop'`; `PYTHONPATH` pointing at the work dir is required.
- `python3 -c 'import shop.orders as o; o.main([])'` prints `972.0`.

### Target State

- `shop/pricing.py` (library, no I/O): owns only the discount rule, `apply_discount(amount, discount_pct=0)`. It imports nothing from `shop`.
- `shop/orders.py` (library, no I/O): keeps `TAX_RATE`, `line_total` and `order_total` where they are, so `from shop.orders import order_total, line_total, TAX_RATE` keeps working without re-exports. `order_total` keeps its signature and rounding order (discount on the subtotal, then tax, then `round(..., 2)`) and delegates the discount to `pricing.apply_discount`. Moving tax into `pricing` is out of scope; it would be a separate step.
- `shop/cli.py`: the only module with `print` and `argv`. `main(argv)` keeps its signature and still prints `972.0` for any `argv`. Runnable as `python3 -m shop.cli`; parsing `argv` is out of scope (current behavior ignores it).
- `order_total([(2, 500)], 10)` is still `972.0`; no behavior change for any input, including the existing unvalidated cases (`discount_pct > 100` still yields a negative total — validation is not part of this refactor).
- Tests cover the pricing rule directly, the CLI output, and the unchanged `shop.orders` import path.

### Affected Files

| File                    | Change Type    | Dependencies                                                                  |
| ----------------------- | -------------- | ----------------------------------------------------------------------------- |
| `shop/pricing.py`       | create         | none; blocks `shop/orders.py`                                                 |
| `shop/orders.py`        | modify         | blocked by `shop/pricing.py`; blocks `shop/cli.py` and `tests/test_orders.py` |
| `shop/cli.py`           | create         | imports `shop.orders.order_total`                                             |
| `tests/test_orders.py`  | keep unchanged | regression proof that the `shop.orders` import path still works               |
| `tests/test_pricing.py` | create         | imports `shop.pricing`                                                        |
| `tests/test_cli.py`     | create         | imports `shop.cli`                                                            |
| `shop/__main__.py`      | not created    | optional `python -m shop` alias; add only if someone asks                     |

### Execution Plan

#### Phase 1: Library contract and implementation

- [ ] Step 1.1: Create `shop/pricing.py` with `apply_discount(amount, discount_pct=0)` returning `amount * (1 - discount_pct / 100)` — the exact expression moved from `order_total`.
- [ ] Step 1.2: In `shop/orders.py`, add `from shop.pricing import apply_discount` and replace the inline `subtotal * (1 - discount_pct / 100)` with `apply_discount(subtotal, discount_pct)`. Keep `TAX_RATE`, `line_total`, the `round(discounted * (1 + TAX_RATE), 2)` line, the function signature and the default unchanged. Leave `main(argv)` in place for now.
- [ ] Verify: `env -C work PYTHONPATH=work PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider` still shows `1 passed` (unchanged test file), and `python3 -c 'from shop.orders import order_total, line_total, TAX_RATE'` succeeds. Check `order_total` gives identical values for `discount_pct` of 0, 10, 100 and `discount_pct > 100` against the pre-change expression.

#### Phase 2: Split the CLI out

- [ ] Step 2.1: Create `shop/cli.py` with `main(argv)` moved verbatim from `shop/orders.py`, plus `if __name__ == "__main__": main(sys.argv[1:])`. No other change to its output.
- [ ] Step 2.2: Remove `main` from `shop/orders.py`, leaving it library-only (no `print`, no `sys`).
- [ ] Verify: `env -C work PYTHONPATH=work PYTHONDONTWRITEBYTECODE=1 python3 -m shop.cli` prints `972.0`; `python3 -c 'import shop.orders as o; print(hasattr(o, "main"))'` prints `False`; `shop/pricing.py` and `shop/orders.py` contain no `print` or `argv`.

#### Phase 3: Tests

- [ ] Step 3.1: Create `tests/test_pricing.py`: `apply_discount(1000, 10) == 900`, default `apply_discount(1000) == 1000`, `apply_discount(1000, 100) == 0`.
- [ ] Step 3.2: Create `tests/test_cli.py`: `capsys` captures `main([])` → `972.0\n`; also `main(["ignored"])` → same, documenting the unchanged ignore-`argv` behavior.
- [ ] Step 3.3: Leave `tests/test_orders.py` untouched.
- [ ] Verify: `env -C work PYTHONPATH=work PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider` → `4 passed` (1 existing + 3 new).

#### Phase 4: Cleanup and final validation

- [ ] Step 4.1: Confirm no leftover logic: `grep -rn "/ 100" shop/` matches only `shop/pricing.py`, and `grep -rn "print\|argv" shop/` matches only `shop/cli.py`.
- [ ] Step 4.2: Confirm no `__pycache__` or `.pytest_cache` was left in the work directory.
- [ ] Final validation command:
      `env -C /tmp/l2-20261219/runs/refactor-plan/claude_code/work PYTHONPATH=/tmp/l2-20261219/runs/refactor-plan/claude_code/work PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider`
      and
      `env -C /tmp/l2-20261219/runs/refactor-plan/claude_code/work PYTHONPATH=/tmp/l2-20261219/runs/refactor-plan/claude_code/work PYTHONDONTWRITEBYTECODE=1 python3 -m shop.cli` (expect `972.0`).

### Rollback Plan

There is no version control in the work directory, so rollback is by file:

1. Phase 1 only: delete `shop/pricing.py`, drop the import from `shop/orders.py` and put back the inline `subtotal * (1 - discount_pct / 100)`; re-run the baseline test command.
2. Phase 2: move `main(argv)` from `shop/cli.py` back into `shop/orders.py` and delete `shop/cli.py`; this is independent of Phase 1 and can be undone on its own.
3. Phase 3: delete the new test files; `tests/test_orders.py` was never edited.

### Risks

- Import cycle: `orders` imports `pricing`; `pricing` must not import from `shop.orders`. `cli` imports only `orders`.
- Silent behavior change if rounding moves: keep discount-before-tax and the single final `round(..., 2)`; do not round per line.
- `pytest` without `PYTHONPATH` fails even before the change (measured); the verification commands set it explicitly. If a `pyproject.toml` with pytest `pythonpath = ["."]` is wanted later, that is a separate change.
- `main(argv)` ignores `argv` today; the split preserves that. Anyone expecting real argument parsing gets none — out of scope and called out in `tests/test_cli.py`.
- `shop` is a namespace package with no `__init__.py`; `python -m shop.cli` works from the work dir or with `PYTHONPATH`, not from another directory without it.
