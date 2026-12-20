# CI fix plan: member discount

## Problem

`pytest tests/` exited with code 1. The only reported failure was `tests/test_pricing.py::test_member_discount` at `tests/test_pricing.py:14`; 41 tests passed (`ci-failure.log:13-17`).

## Diagnosis

`compute_price([{'qty': 1, 'unit': 10}], True, None)` returned `10` instead of `9` (`ci-failure.log:8-11`). The result equals the subtotal (`1 × 10`). The test expects a reduction of `1`, or `10%` for this example. The log does not establish a general discount rate or explain why the reduction is missing.

## Proposed changes

1. Check the `compute_price` signature, pricing rules, and PR diff. Confirm what `None` means and whether this member qualifies for the discount without that optional input.
2. If `9` is correct, trace the subtotal through the membership check and final return. Check whether the `None` path skips the discount or a later step overwrites the discounted total. Fix the first incorrect step and keep the existing assertion. Change the expectation only if an approved pricing rule requires it.
3. Check for a matching non-member test with the same cart and `None`. If missing, add it to verify that only eligible customers receive the discount.

## Validation

1. Run `pytest tests/test_pricing.py::test_member_discount` before the fix to reproduce `10 != 9`, then again after the fix to confirm it passes.
2. Run `pytest tests/test_pricing.py` to verify member and non-member pricing together.
3. Run `pytest tests/` and confirm the PR's corresponding CI check passes with zero failures and exit code 0.

This plan uses only the supplied log. The implementation and live PR were not available for verification. No tests were run or code changed.
