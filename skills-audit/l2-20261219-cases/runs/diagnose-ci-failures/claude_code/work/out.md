# CI failure diagnosis and fix plan

## Failed check

- Check: `Run pytest tests/`
- Log: `ci-failure.log` (2026-12-18T10:02:11Z)
- Result: 1 failed, 41 passed

## Failure

```
tests/test_pricing.py::test_member_discount
    assert compute_price([{'qty': 1, 'unit': 10}], True, None) == 9
E   assert 10 == 9
```

`compute_price` receives `is_member=True` and a third argument of `None`, yet returns the undiscounted price `10` instead of the 10% member price `9`.

## Root-cause hypothesis

`compute_price` appears to skip the member discount when the third argument is `None`. Likely causes, in order of probability:

1. The member-discount branch is guarded on the third argument being truthy (for example, `if is_member and code:` or `if is_member and discount is not None:`), so a `None` coupon/discount code suppresses the member discount.
2. The member discount and the third argument are mutually exclusive in an `if/elif` chain, and the `None` path returns early before the member branch.
3. The default discount rate is computed from the third argument, leaving the member rate at 0% when it is `None`.

The source of `compute_price` is not in this workspace, so the exact line is unconfirmed until the working tree is inspected.

## Proposed changes

1. Open the pricing module defining `compute_price` and locate the `is_member` handling.
2. Make the member discount independent of the third argument: when `is_member` is `True`, apply the 10% member discount regardless of whether the third argument is `None`.
3. Decide and encode the intended interaction between the member discount and the third argument (e.g. whether they stack, or the better of the two applies) from the function's existing documentation/tests. Do not guess silently: if the test suite does not specify it, state the chosen rule in the plan/PR and add a test for it.
4. Keep the change at the root cause in `compute_price`; do not special-case the test input.

## Validation steps

- Run the failing test alone: `pytest tests/test_pricing.py::test_member_discount`
- Run the full suite: `pytest tests/`
- Confirm all other 41 tests still pass, especially any tests covering the third argument and non-member prices.
