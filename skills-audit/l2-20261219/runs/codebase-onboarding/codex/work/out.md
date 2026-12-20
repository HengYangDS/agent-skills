# Shop onboarding

Shop is a small Python package for calculating totals and placing orders. Its main module, [`shop/orders.py`](shop/orders.py), offers two entry points. Call `order_total(lines, discount_pct=0)` for a quote or `place_order(customer, lines, discount_pct=0)` to save an order and get it back.

## Follow an order

Run `python3 -m shop.cli Ada` from the repository root. It prints `1000.0`. Start with the command-line entry point and follow the calls to see where that number comes from.

1. [`shop/cli.py`](shop/cli.py) — `main` takes the customer name from the first argument. It calls `place_order` with a fixed cart, `[(1, 1000)]`, and prints the returned order’s `total`.
2. [`shop/orders.py`](shop/orders.py) — `place_order` calls `order_total`. Each line is a `(quantity, unit_price)` pair. `line_total` multiplies the two values, and `order_total` sums the products before applying the discount.
3. [`shop/pricing.py`](shop/pricing.py) — `apply_discount` reduces the subtotal by the given percentage and rounds the result to two decimal places. The CLI uses the default 0% discount.
4. [`shop/store.py`](shop/store.py) — `save_order` appends the order to the in-memory `ORDERS` list and returns its index. `place_order` returns the dictionary itself, `{"customer": "Ada", "total": 1000.0}`. The list lasts only until the process exits.

## Run the test

With pytest installed, run `PYTHONPATH=. pytest -q tests/test_orders.py` from the repository root. [`test_order_total`](tests/test_orders.py) checks that two items at 500 each with 10% off total 900. It exercises pricing without saving an order or running the CLI.
