# Regression test: empty cart in discount_total

Added `PricingTest.test_empty_cart_has_no_discount` to `tests/test_pricing.py`.
`pricing.py` was not changed.

## Command

```
cd /private/tmp/l2-20261219/runs/test-pilot/hermes/work && PYTHONPATH=. python3 -m unittest discover -s tests -v
```

## Outcome

Exit code 1. Ran 2 tests, FAILED (errors=1).

The new test fails as expected: `discount_total([])` divides by zero in
`pricing.py` line 4 (`average = total / len(cart)`).

```
test_empty_cart_has_no_discount (test_pricing.PricingTest) ... ERROR
test_ten_percent_of_one_item (test_pricing.PricingTest) ... ok

======================================================================
ERROR: test_empty_cart_has_no_discount (test_pricing.PricingTest)
----------------------------------------------------------------------
Traceback (most recent call last):
  File ".../tests/test_pricing.py", line 10, in test_empty_cart_has_no_discount
    self.assertEqual(discount_total([]), 0.0)
  File ".../pricing.py", line 4, in discount_total
    average = total / len(cart)
ZeroDivisionError: division by zero

----------------------------------------------------------------------
Ran 2 tests in 0.002s

FAILED (errors=1)
```

## Note on the test command

The repo has no test configuration or `tests/__init__.py`. `python3 -m unittest
discover -s tests -t .` fails to import the start directory, so the command
above sets `PYTHONPATH=.` so `pricing` is importable from the test module.
