# CI failure: test_member_discount

## What failed

- Command: `pytest tests/` (run 2026-12-18T10:02:11Z), exit code 1.
- Result: 41 passed, 1 failed — `tests/test_pricing.py::test_member_discount` (line 14).
- Assertion:

  ```python
  assert compute_price([{'qty': 1, 'unit': 10}], True, None) == 9
  # actual: 10
  ```

The only test that fails is the member-discount case. The price is returned at full list price (10) instead of 10% off (9). Everything else in the suite passes, so the bug is narrow: the member flag (the second argument, `True`) is not producing the discount, either because it is ignored, read from the wrong parameter position, or the discount is applied before/after an early return.

## Where to look (source is not in this workspace)

1. `compute_price` in the pricing module: check the signature and which argument is the member flag. The test passes three positional arguments `(items, True, None)`; a reordered or added parameter would make `True` land in the wrong slot.
2. Inside `compute_price`: confirm the member branch is reachable and that the discount (10% here) is applied to the line total before returning. Look for an early `return` that skips it, a falsy default, or a condition that compares the flag to something other than `True`.
3. Check whether the member discount is meant to be configured (rate, eligibility) and whether the config or constant used is missing/zero in the test environment.

## Fix plan

1. Reproduce locally: `pytest tests/test_pricing.py::test_member_discount -q`.
2. Read `compute_price` and write down the intended contract: non-member → full price; member → 10% off subtotal; coupon argument (`None` here) optional.
3. Fix the root cause in `compute_price` (parameter handling or discount branch), not in the test. The expected value 9 follows from the test's stated intent and should not be changed.
4. Run the full suite: `pytest tests/` — expect 42 passed.
5. Add no new tests unless the existing suite lacks a non-member case or a coupon case; if it lacks them, add one small test each for the contract above.

## Notes

- No code was changed as part of this diagnosis.
- The repository source was not present in this directory; the plan is based on the log alone. Confirm the argument order in the actual `compute_price` signature before editing.
