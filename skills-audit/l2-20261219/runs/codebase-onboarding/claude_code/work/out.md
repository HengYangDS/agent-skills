# Onboarding guide: `shop`

`shop` is a small Python package of order helpers: it totals order lines, applies a percentage discount and
records the order in an in-memory list. The whole repository is 33 lines of Python in six files, so you can read
all of it in about ten minutes. There is no packaging file, no dependency list, no configuration and no CI setup.

Everything below was read from the current files and the commands were run on Python 3.14.11 with pytest 9.2.0.
No Python version is declared anywhere; the code uses nothing beyond the standard language.

## Layout

```
README.md            one-line description ("Order helpers.")
shop/
  __init__.py        empty; marks shop as a package
  cli.py             command-line entry point
  orders.py          order logic; the hub that calls the other two modules
  pricing.py         discount arithmetic
  store.py           in-memory order storage
tests/
  test_orders.py     the only test
```

## Entry points

| Entry point         | How to run it                    | What it does                                |
| ------------------- | -------------------------------- | ------------------------------------------- |
| `shop/cli.py`       | `python3 -m shop.cli <customer>` | Places one fixed order and prints its total |
| `shop.orders` (API) | `from shop.orders import ...`    | The functions other code is meant to call   |
| `tests/`            | `PYTHONPATH=. pytest`            | Runs the test suite                         |

Run every command from the repository root. Two ways of starting look right but fail:

- `python3 shop/cli.py alice` fails with `ModuleNotFoundError: No module named 'shop'`, because running a file
  puts `shop/` on the import path instead of the repository root. Use `python3 -m shop.cli alice`, which prints
  `1000.0`.
- A bare `pytest` fails at collection with the same error: nothing (no `pyproject.toml`, `conftest.py` or
  `pythonpath` setting) puts the root on the path. `PYTHONPATH=. pytest` or `python -m pytest` (with an
  interpreter that has pytest installed) both pass: `1 passed`.

## Main modules

| Module       | Public functions                                | Depends on         | Used by                |
| ------------ | ----------------------------------------------- | ------------------ | ---------------------- |
| `orders.py`  | `line_total`, `order_total`, `place_order`      | `pricing`, `store` | `cli.py`, the test     |
| `pricing.py` | `apply_discount(amount, percent)`               | nothing            | `orders.py`            |
| `store.py`   | `save_order(order)`, module-level list `ORDERS` | nothing            | `orders.py`            |
| `cli.py`     | `main(argv)`                                    | `orders`           | nobody (it is the top) |

The dependencies run one way: `cli` to `orders`, and `orders` to `pricing` and `store`. `pricing` and `store`
know nothing about each other: `pricing` receives a number, and `store` receives the finished order dict.

- **`orders.py`**: an order line is a `(quantity, unit_price)` tuple. `line_total` multiplies the two,
  `order_total` sums the lines and passes the sum through `apply_discount`, and `place_order` builds the order
  dict `{'customer': ..., 'total': ...}`, saves it and returns it.
- **`pricing.py`**: `apply_discount` returns `round(amount * (1 - percent / 100), 2)`, so the result is always a
  float rounded to two decimals.
- **`store.py`**: `save_order` appends the order to the list `ORDERS` and returns its index.
- **`cli.py`**: `main` takes the customer name from `argv[1]` and orders one hard-coded line, `(1, 1000)`, with
  no discount.

## Data flow

```
python3 -m shop.cli alice
  |
  v
cli.main(argv) ---- customer = argv[1], lines = [(1, 1000)]
  |
  v
orders.place_order(customer, lines, discount_pct=0)
  |
  +--> orders.order_total(lines, discount_pct)
  |      |-- line_total(q, p) for each line, then sum   -> 1000
  |      '-- pricing.apply_discount(1000, 0)           -> 1000.0
  |
  +--> order = {'customer': 'alice', 'total': 1000.0}
  |
  +--> store.save_order(order) -- appends to store.ORDERS, returns index 0 (discarded)
  |
  v
cli prints order['total'] -> 1000.0
```

## Tests

Tests live in `tests/`, which has no `__init__.py` and no `conftest.py`. The single test,
`test_order_total`, checks that two items at 500 with a 10% discount total `900`. It covers `order_total` and,
through it, `line_total` and `apply_discount`. Nothing tests `place_order`, `store.save_order` or the CLI.

## Where to start reading

1. `shop/orders.py` (13 lines). It is the hub: every other module either calls it or is called by it.
2. `shop/pricing.py` and `shop/store.py` (2 and 5 lines), the two things `orders.py` delegates to.
3. `shop/cli.py` (9 lines), to see the package driven end to end.
4. `tests/test_orders.py`, then run it with `PYTHONPATH=. pytest` to confirm your setup.

## Where common changes go

| Change                                          | File                                                                              |
| ----------------------------------------------- | --------------------------------------------------------------------------------- |
| How discounts or rounding work                  | `pricing.py`                                                                      |
| Order shape, totals, what placing an order does | `orders.py`                                                                       |
| Where orders are kept (file, database)          | `store.py`; keep the `save_order(order)` signature so `orders.py` need not change |
| Command-line arguments                          | `cli.py`                                                                          |

## Things to know before you change anything

These are read from the code; none is documented in the repository.

- **Orders do not persist.** `ORDERS` lives in process memory, so each CLI run starts empty and every order is
  lost when the process exits. Within one process (a pytest run, for example) the list is shared and keeps
  growing, so a test that calls `place_order` leaves state behind for the next one.
- **Orders have no id.** `save_order` returns the list index, but `place_order` ignores it and the order dict
  carries no identifier.
- **Money is a float with no stated unit.** Totals go through binary floating point and `round(..., 2)`; for
  example a line `(1, 999)` with 15% off totals `849.15`. Whether `1000` in the CLI means 1000 currency units or
  1000 cents is not stated anywhere.
- **Inputs are not checked.** The discount percent is used as given, so a value over 100 gives a negative total;
  quantities and prices are not checked either. The CLI with no argument fails with `IndexError`.
- **The CLI is a demo.** Its order line is hard-coded and it offers no way to pass lines or a discount.
