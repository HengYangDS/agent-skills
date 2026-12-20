# Review of 8a80de1 "lookup by id"

Scope: `src/orders.py` (+5/-1). No tests in the repo.

## Problems

1. **SQL injection (high)** — `src/orders.py:2`
   `f"select * from orders where id = {order_id}"` interpolates the argument straight into SQL.
   Any caller passing a string such as `"1 or 1=1"` reads the whole table. Use the driver's
   placeholder (`db.query("select * from orders where id = ?", (order_id,))` or the
   project's equivalent) and never format SQL.

2. **Unhandled empty result (medium)** — `src/orders.py:3`
   `rows[0]` raises `IndexError` when no order matches. A lookup by id should return `None`
   (or raise a documented `NotFound`) so callers can handle a missing order; the previous
   code at least returned the raw result without crashing.

3. **Wrong total, silent data loss (medium–high)** — `src/orders.py:6`
   `order.items[0].price * order.qty` only counts the first line item and ignores the rest.
   Unless the model guarantees exactly one item (it is not visible here and not checked),
   this under-reports every multi-item order. Sum over all items. It also raises
   `IndexError`/`AttributeError` on an order with no items; decide that case explicitly.

4. **Unrelated change in this commit (low)** — the commit is titled "lookup by id" but also
   adds `total()`. Unrelated additions belong in their own commit; the function has no
   tests either.

5. **No tests (low)** — none of the three behaviors above (injection input, missing id,
   multi-item order, empty order) is covered. Add a small test per case.
