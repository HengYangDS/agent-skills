# Empty-cart regression test run

Command (run from `/tmp/l2-20261219/runs/test-pilot/claude_code/work`):

```
python3 -m unittest discover -s tests -v
```

Outcome: exit code 1, FAILED (errors=1). The existing test passes; the new `test_empty_cart` errors in `pricing.discount_total` with `ZeroDivisionError: division by zero` at `pricing.py` line 4 (`average = total / len(cart)`), as expected before the bug is fixed.

```
test_empty_cart (test_pricing.PricingTest.test_empty_cart) ... ERROR
test_ten_percent_of_one_item (test_pricing.PricingTest.test_ten_percent_of_one_item) ... ok

======================================================================
ERROR: test_empty_cart (test_pricing.PricingTest.test_empty_cart)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/l2-20261219/runs/test-pilot/claude_code/work/tests/test_pricing.py", line 10, in test_empty_cart
    self.assertEqual(discount_total([]), 0.0)
                     ~~~~~~~~~~~~~~^^^^
  File "/private/tmp/l2-20261219/runs/test-pilot/claude_code/work/pricing.py", line 4, in discount_total
    average = total / len(cart)
              ~~~~~~^~~~~~~~~~~
ZeroDivisionError: division by zero

----------------------------------------------------------------------
Ran 2 tests in 0.001s

FAILED (errors=1)
```
