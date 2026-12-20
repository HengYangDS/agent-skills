# Orders data context

**Revenue includes only paid orders from non-test customers.** Report refunds separately.

## Grain, keys and joins

- **Grain:** Each row in `orders.csv` represents one order record, including records marked `refund`.
- **Key:** `order_id` is non-null and unique in this file. Recheck both conditions on each new export before counting rows as orders.
- **Joins:** No join is needed. `customer` is a label, not a verified customer key. The file has no field linking a refund to its original sale. If you add another table, ensure each order still appears exactly once before summing amounts.

## Metric definitions

Exclude `customer = 'test_account'` from all business metrics. With the CSV loaded as `orders`, this query returns the paid order count and revenue in cents:

```sql
SELECT COUNT(*) AS paid_orders, SUM(amount_cents) AS revenue_cents
FROM orders
WHERE customer <> 'test_account'
  AND status = 'paid';
```

For **signed refunds**, use the same customer filter and sum `amount_cents` where `status = 'refund'`. Refunds are already negative. Keep their sign and leave them out of paid revenue.

## Gotchas

- `amount_cents` is in integer cents. Sum first, then divide by `100.0` for display in major currency units. The file does not specify the currency.
- `created_at` is a creation date (`YYYY-MM-DD`), not a confirmed payment date. The file gives no reporting time zone.

## Check against the 2026-12-01 to 2026-12-02 export

Of the three rows, order `2` is a paid test order (99,999 cents). Excluding it leaves **one paid order** (`1`) worth **1,250 cents (12.50)** and one refund (`3`) of **−500 cents (−5.00)**. Adding the two signed amounts gives 750 cents, not revenue.
