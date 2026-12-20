# Review: commit f02b338 "lookup by id"

Diff reviewed: `git show HEAD` (`src/orders.py`, +5 / -1, against `26da58c base`).

## Findings

### 1. [Blocker / Security] SQL injection in `find_order` — `src/orders.py:2`

```python
rows = db.query(f"select * from orders where id = {order_id}")
```

`order_id` is interpolated straight into the SQL string with an f-string. Any untrusted
value such as `1 OR 1=1`, `1; DROP TABLE orders`, or a quoted string changes the query
and can read, modify or drop arbitrary data. The previous version passed the id as a
separate argument (`db.query("select * from orders where id = ", order_id)`), which
looked like a parameter-binding call; the commit removed that path instead of fixing
the missing placeholder.

Fix: use the driver's bound parameter, e.g.

```python
rows = db.query("select * from orders where id = %s", (order_id,))
```

(use `?` or `:id` to match whatever `db.query` expects), and never interpolate user
input into SQL.

### 2. [High / Correctness] `total()` ignores every item after the first — `src/orders.py:5-6`

```python
def total(order):
    return order.items[0].price * order.qty
```

Only `items[0]` is charged. An order with two or more lines is under-totaled, and if
`items` is empty this raises `IndexError`. It also leaves undefined whether `qty` is
per-item or order-wide. If `qty` is per item:

```python
return sum(item.price * item.qty for item in order.items)
```

If `order.qty` applies to all items:

```python
return order.qty * sum(item.price for item in order.items)
```

Decide which model the data uses, and handle the empty-items case explicitly.

### 3. [Medium / Runtime error] `rows[0]` raises `IndexError` when no order matches — `src/orders.py:3`

A lookup for a non-existent id crashes with `IndexError: list index out of range`, which
is indistinguishable from a bug in the caller. The function gives callers no way to tell
"not found" from an internal error.

Fix: return `None` (or raise a named `OrderNotFound`) when `rows` is empty:

```python
return rows[0] if rows else None
```

If the API contract is "raises", document it and raise a domain error rather than letting
`IndexError` escape.

### 4. [Medium / Testing] No tests for either function

The repository has no tests and the commit adds none. Missing cases that would have
caught findings 2 and 3: not-found id, multiple items, empty items, zero/negative qty,
and an id containing quotes or SQL metacharacters (now a security test).

### 5. [Low / Scope and naming] Unrelated function added under a lookup commit

The commit message says "lookup by id" but also adds `total(order)`, which is unrelated
to lookup and carries its own correctness problem. Split unrelated behavior into its own
change (and commit message), so each change can be reviewed and reverted on its own.

`order.items[0].price * order.qty` also mixes per-item (`items[0].price`) with
order-level (`order.qty`) fields; confirm against the actual data model (floats vs.
`Decimal` for money is worth deciding before this ships).

## Summary

Request changes: finding 1 is a security blocker; finding 2 is a wrong-results bug in the
new `total()`; finding 3 is an unhandled runtime error; findings 4 and 5 are test and
scope follow-ups.
