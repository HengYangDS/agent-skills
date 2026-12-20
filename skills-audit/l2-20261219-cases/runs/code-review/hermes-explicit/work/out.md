# Code review: 5cb7936 lookup by id

## Blocking

1. **SQL injection (src/orders.py:2).** The commit replaces the parameterized call
   `db.query("select * from orders where id = ", order_id)` with
   `db.query(f"select * from orders where id = {order_id}")`. `order_id` is now
   interpolated straight into SQL, so any caller-supplied value (e.g. `1 OR 1=1`
   or `1; DROP TABLE orders`) is executed as SQL. This is a regression from the
   base commit, not a new feature. Use a bound parameter again:
   `db.query("select * from orders where id = ?", order_id)` (match the driver's
   placeholder style).

2. **IndexError on missing orders (src/orders.py:3).** `rows[0]` raises when no
   row matches. Callers asking "look up by id" will pass ids that do not exist.
   Return `None` for an empty result (`return rows[0] if rows else None`) or
   raise a defined not-found error.

3. **`total()` is wrong for most orders (src/orders.py:6).** It returns
   `order.items[0].price * order.qty`:
   - It ignores every item after the first. If `qty` is a per-order count this is
     wrong for multi-item orders; if items carry their own quantity it is wrong
     too. Sum over all items instead:
     `return sum(item.price * item.qty for item in order.items)`.
   - It raises `IndexError` on an order with no items.
   - It silently assumes the model fields (`items`, `price`, `qty`) exist and are
     numeric; there is no validation and no test pinning the contract.

## Test coverage

No tests were added. At minimum add tests for: a hit and a miss in
`find_order` (missing id returns `None`/not-found), an id containing SQL
metacharacters, and `total()` with zero, one, and multiple items.

## Notes

- `total()` is an unrelated addition riding on a "lookup by id" commit; split
  it into its own change so the fix for the injection can land alone.
- No other callers exist in this repository yet, so fixing these now is cheap.
