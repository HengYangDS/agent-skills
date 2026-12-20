# Pricing regression

Command run from the repository root:

```sh
nice -n 15 python3 -B -m unittest discover -s tests -v
```

`nice` reported `setpriority: Operation not permitted`, but the suite ran and exited with status 1: `Ran 2 tests in 0.001s`, `FAILED (errors=1)`.

- `test_ten_percent_of_one_item` passed.
- `test_empty_cart_has_no_discount` expected `discount_total([])` to return `0.0`. Instead, `total / len(cart)` at `pricing.py:4` raised `ZeroDivisionError: division by zero`.
