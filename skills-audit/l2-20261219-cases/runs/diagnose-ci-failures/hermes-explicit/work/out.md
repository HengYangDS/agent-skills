# Fix plan: `test_member_discount` failure

## Problem statement

CI run of `pytest tests/` (2026-12-18T10:02:11Z) failed one test, 41 passed:

`tests/test_pricing.py::test_member_discount` — `assert 10 == 9`

The call `compute_price([{'qty': 1, 'unit': 10}], True, None)` returned `10`; the test expects `9`.

## Current state

- Input: one line item, `qty=1`, `unit=10` (subtotal 10); member flag `True`; third argument `None`.
- Actual: `compute_price` returns the undiscounted subtotal, 10.
- Expected: 10% member discount → 9 (`10 * 0.9`).
- Failure is in `compute_price` in the pricing module (imported by `tests/test_pricing.py`; exact definition not in the log). Other 41 tests pass, so the regression is specific to the member-discount path — most likely the member flag is ignored, the discount is applied only for a non-`None` third argument, or the discount constant is zero.

## Proposed changes

1. Read `compute_price` and confirm how the member flag and the `None` third argument (likely a coupon/promo code) are handled.
2. Apply the 10% member discount whenever the member flag is `True`, independent of whether a coupon is passed; keep existing behavior for non-members and for coupon handling.
3. If a rounding rule is applied, confirm it matches the other passing pricing tests.

## Validation

- `pytest tests/test_pricing.py::test_member_discount` passes.
- `pytest tests/` — all 42 pass.
- Project lint/format/source gates as declared in the repo.
