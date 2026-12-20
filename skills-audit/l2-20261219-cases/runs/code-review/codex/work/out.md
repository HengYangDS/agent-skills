# Review of `e10c879` — lookup by id

**Request changes.** The lookup embeds the ID in SQL, and the new total depends on item order.

## High — `src/orders.py:2` — SQL injection risk

`find_order` now passes `db.query` a single SQL string instead of passing `order_id` separately. If untrusted text reaches this function, it can change the query predicate and cause the lookup to return an unrelated order. Use the database adapter's parameter placeholder and bind the ID separately. Test that changing the ID changes only the bound value, not the SQL text.

## High — `src/orders.py:6` — Incorrect totals for mixed prices

`total` multiplies the first item's price by the entire order quantity. With one unit at 10 and one at 20, `qty = 2` gives `10 × 2 = 20`; reversing the items gives `20 × 2 = 40`. Both should cost `10 + 20 = 30`. Sum each line's price times its own quantity and test both item orders.

## Medium — `src/orders.py:3` — Missing orders raise `IndexError`

The previous function returned the query result unchanged. The new `rows[0]` returns a single row and raises `IndexError` when the query returns `[]`. Define the lookup contract explicitly: preserve the result collection for existing callers, or document a single-row result and handle a miss with `None` or a domain-specific error. Test both a hit and a miss.

## Medium — `src/orders.py:6` — Empty orders raise `IndexError`

`order.items[0]` fails for `items = []` even when `qty = 0`. If empty orders are valid, the line sum should return zero. Otherwise, reject them explicitly at validation. Test the chosen behavior.

## Verification

I reproduced both exceptions and both incorrect totals with in-memory objects. A database stub recorded one SQL argument containing the ID. The repository has no callers, adapter implementation, order schema, or tests to establish input trust, the intended return type, or whether empty orders are valid. I did not run a live database query.
