## Refactor Plan: Extract discount pricing and separate the CLI

### Current State

`shop/orders.py` sums `line_total(qty, unit_price)` across the order, applies a percentage discount to the subtotal, adds 8% tax, then rounds once to two decimal places. The same file defines `main(argv)`, which ignores its arguments, prints the total for two units at 500 with a 10% discount, and returns `None`. Running `python3 -m shop.orders` does not call `main`.

`tests/test_orders.py` checks that the example costs `972.0`. This is the only test. The workspace has no other callers, packaging metadata, or registered CLI entry point.

### Target State

Keep dependencies one-way: `shop.cli` → `shop.orders` → `shop.pricing`.

- `shop.pricing.apply_discount(subtotal, discount_pct)` returns the discounted amount before tax, without rounding or I/O.
- `shop.orders` keeps `line_total(qty, unit_price)`, `order_total(lines, discount_pct=0)`, `TAX_RATE`, aggregation, tax, and final rounding. Library callers keep their existing imports.
- `shop.cli.main(argv)` owns the example and printing. `python3 -m shop.cli` runs it once. Importing either layer stays silent.

### Affected Files

| File                    | Change Type | Dependencies                                             |
| ----------------------- | ----------- | -------------------------------------------------------- |
| `tests/test_orders.py`  | Modify      | Pin current totals before changing `order_total`.        |
| `shop/pricing.py`       | Create      | Define the helper before calling it from `order_total`.  |
| `tests/test_pricing.py` | Create      | Check the helper before wiring it into orders.           |
| `shop/orders.py`        | Modify      | Use pricing first; move `main` only with the CLI change. |
| `shop/cli.py`           | Create      | Import the existing `order_total` from `shop.orders`.    |
| `tests/test_cli.py`     | Create      | Exercise the moved callable and the new module entry.    |

### Execution Plan

Run commands from the workspace root. Keep the pricing and CLI changes separate so each can be backed out independently.

#### Phase 1: Pin the existing contracts

- [ ] Step 1.1: Run `PYTHONPATH=. pytest -q tests/test_orders.py`. Call `python3 -c 'from shop.orders import main; assert main([]) is None'` and record the single output line `972.0`.
- [ ] Step 1.2: Keep the original assertion. In `tests/test_orders.py`, cover empty lines (`0.0`), `[(2, 500)]` with the default discount (`1080.0`) and 100% off (`0.0`), and `[(2, 500), (1, 50)]` with `discount_pct=10` (`1020.6`). Add `[(1, 0.16)]` at 10% off (`0.16`) to catch premature rounding.
- [ ] Verify: Rerun the order tests against the unchanged implementation. Resolve any mismatch before extracting code.

#### Phase 2: Extract discount arithmetic

- [ ] Step 2.1: In `shop/pricing.py`, define `apply_discount(subtotal, discount_pct)` using the existing expression `subtotal * (1 - discount_pct / 100)`. Leave the default argument on `order_total`.
- [ ] Step 2.2: In `tests/test_pricing.py`, check that 0% leaves 1000 unchanged, 10% yields 900, 100% yields zero, and 10% off 0.16 yields approximately 0.144. Run `PYTHONPATH=. pytest -q tests/test_pricing.py`.
- [ ] Step 2.3: In `shop/orders.py`, import `apply_discount` from `.pricing` and replace only the inline discount expression with `apply_discount(subtotal, discount_pct)`. Leave `main` in place for this phase.
- [ ] Verify: Run `PYTHONPATH=. pytest -q tests/test_pricing.py tests/test_orders.py` and repeat the Phase 1 call to `main`. Expect the same output and return value.

#### Phase 3: Move the CLI and test the boundary

- [ ] Step 3.1: Check downstream launchers for `shop.orders.main` and `from shop.orders import main`. Coordinate the import change with any consumers before removing that name. If a consumer cannot migrate, pause the CLI move and keep Phase 2 intact.
- [ ] Step 3.2: Move `main(argv)` from `shop/orders.py` to `shop/cli.py` in one change. Import `order_total` from `.orders`, keep the example unchanged, and call `main(sys.argv[1:])` only inside the module's `__main__` guard. Update any confirmed callers to `shop.cli.main` in the same change.
- [ ] Step 3.3: In `tests/test_cli.py`, capture `main([])` and check `None` and exact stdout `972.0\n`. In fresh Python processes, check that importing all three modules is silent and running `-m shop.cli` exits successfully with that same single line and empty stderr.
- [ ] Verify: Run `PYTHONPATH=. pytest -q tests/test_cli.py tests/test_orders.py`. Confirm the CLI uses the library result rather than calculating a second total.

#### Phase 4: Review and validate

- [ ] Step 4.1: Review the final imports and call sites. Confirm the discount formula lives only in pricing, tax and rounding only in orders, and printing only in the CLI. Keep argument parsing, packaging, and currency-type changes out of this refactor.
- [ ] Verify: Run `PYTHONPATH=. pytest -q && python3 -m shop.cli`. All tests must pass, and the CLI must print `972.0` exactly once.

### Rollback Plan

1. If the CLI move fails, restore `main(argv)` and any changed launchers together to their Phase 2 state. Withdraw only the new CLI module and its tests. Repeat the Phase 2 checks.
2. If pricing changes a total, restore the inline expression and its original imports before withdrawing the helper and its tests. Keep the Phase 1 regression cases and rerun them. Restore only this refactor's edits, not unrelated work.

### Risks

- **Rounding drift:** Rounding `0.144` before tax produces `0.15` after tax instead of `0.16`. Keep the original operation order and round only the taxed total.
- **Changed discount policy:** The current formula accepts percentages outside 0–100. Preserve that behavior; validation or clamping would be a separate decision.
- **Broken entry points or circular imports:** External callers are not visible here. Check them before the move; importing the CLI back into orders to preserve `main` would reverse the dependency.
