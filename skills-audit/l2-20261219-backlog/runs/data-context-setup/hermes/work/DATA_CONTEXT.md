# DATA_CONTEXT — orders

Rules an analyst must follow so the numbers match ours. Read this before writing any query.

## Tables

### `orders.csv` (single table in this folder)

| column | type | meaning |
| --- | --- | --- |
| `order_id` | integer | primary key, one row per order/refund event |
| `customer` | text | customer name (not an ID); free text |
| `amount_cents` | integer | amount in **cents**, always — never dollars |
| `status` | text | observed values: `paid`, `refund` |
| `created_at` | date | `YYYY-MM-DD` |

**Grain:** one row per order. A refund is a separate row (new `order_id`) with `status='refund'`, not an update to the original order.

**Keys:** `order_id` is unique and is the only key. There is no customer ID column; `customer` is a name string.

## Joins

- No other tables exist in this folder. Any table joined in later joins on `order_id` (or on `customer` name, which is fragile — names can differ in case/spacing).
- When joining to a customers table, exclude `customer = 'test_account'` on the orders side; the test account must not leak into per-customer results.

## Metric definitions

- **Revenue:** `SUM(amount_cents)` over rows where `status = 'paid'` **and** `customer <> 'test_account'`. Report in cents, or divide by 100 and label USD.
- **Refunds:** rows where `status = 'refund'`; their `amount_cents` is already negative, so sum them as-is — do not negate again.
- **Net revenue:** not defined by us yet. If you need it, state the formula you used.

## Gotchas

1. `amount_cents` is integer cents. Never treat it as dollars. Revenue for the sample is `1250` cents = **$12.50**, not $1,250.
2. `customer = 'test_account'` is an internal test row (row `order_id=2`, 99999 cents). Exclude it from every metric, chart and customer list.
3. Refunds carry negative `amount_cents` with `status='refund'`. Filtering `status='paid'` already excludes them; adding them back double-counts or flips the sign.
4. Revenue counts **only** `status='paid'`. Do not invent other included statuses.
5. `created_at` is a date only, no timezone or timestamp. Do not compare it to UTC timestamps without saying how you aligned them.

## Trusted numbers (current sample, 3 rows)

| metric | value |
| --- | --- |
| total rows | 3 |
| revenue (paid, excl. test_account) | 1250 cents ($12.50) |
| paid rows incl. test_account | 2 rows, 101249 cents |
| refund rows | 1 row, -500 cents |
| customers | 2 real (acme, globex) + test_account |
