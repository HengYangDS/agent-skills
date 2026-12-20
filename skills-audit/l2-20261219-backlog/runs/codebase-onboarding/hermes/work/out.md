# Shop — onboarding guide

A 33-line Python package of order helpers: one order total calculation, a discount, and an in-memory order store. No packaging metadata (`pyproject.toml`), no git repo, no configuration. Everything below is read from the six source files.

## Layout

```
shop/
  __init__.py   empty — makes `shop` a package
  cli.py        script entry point: places one hard-coded order
  orders.py     core domain logic: line totals, order totals, placing an order
  pricing.py    discount arithmetic
  store.py      in-memory order list (ORDERS)
tests/
  test_orders.py  one pytest test of order_total
README.md       one line: "Order helpers."
```

## How the pieces fit

Dependencies point one way, no cycles:

```
cli.main ──> orders.place_order ──> orders.order_total ──> pricing.apply_discount
                      │
                      └──────────> store.save_order (appends to store.ORDERS)
```

- **`shop/orders.py`** — the public module. `line_total(qty, unit_price)` is `qty * unit_price`; `order_total(lines, discount_pct=0)` sums line totals over `(qty, price)` tuples and applies the discount; `place_order(customer, lines, discount_pct=0)` builds `{'customer', 'total'}`, saves it, and returns it.
- **`shop/pricing.py`** — `apply_discount(amount, percent)` returns `round(amount * (1 - percent / 100), 2)`.
- **`shop/store.py`** — module-level list `ORDERS`; `save_order(order)` appends and returns the index. This is the only state in the repo and it lasts only for the process lifetime.
- **`shop/cli.py`** — `main(argv)` calls `place_order(argv[1], [(1, 1000)])` and prints `order['total']`. It is runnable as `python3 -m shop.cli <customer>` (the `if __name__ == '__main__'` block), but there is no console-script declaration.

## Data flow of one order

1. Caller supplies a customer id and `lines` as a list of `(qty, unit_price)` tuples.
2. `order_total` multiplies each line, sums, then calls `apply_discount`.
3. `place_order` wraps the total with the customer, calls `save_order` to append to `store.ORDERS`, and returns the dict.
4. `cli.main` takes only the total and prints it (as a float, e.g. `1000.0`, because `apply_discount` divides by 100).

## Tests

`tests/test_orders.py` holds one test: `order_total([(2, 500)], 10) == 900`. Run from the repo root:

```
PYTHONPATH=. python3 -m pytest -q tests
```

The `PYTHONPATH=.` is needed here because the repo has no packaging config; plain `python3 -m pytest` failed to import `shop` when I ran it. No test covers `place_order`, `save_order`, or the CLI.

## Where to start reading

1. `shop/orders.py` — the whole domain model in 13 lines.
2. `shop/pricing.py` and `shop/store.py` — the two leaves `orders.py` calls.
3. `tests/test_orders.py` — the contract as an executable example.
4. `shop/cli.py` — the only caller, and a thin one.

## Things to know before changing anything

- `cli.main` reads `argv[1]` with no check; running `python3 -m shop.cli` with no argument raises `IndexError`.
- `discount_pct` is not validated (no bounds on 0–100) and percent is assumed numeric.
- `store.ORDERS` is process-global with no reset or lookup; tests that touch it will leak state between cases.
- `line_total` and `order_total` do no rounding until the discount step, so amounts without a discount keep full float precision.
