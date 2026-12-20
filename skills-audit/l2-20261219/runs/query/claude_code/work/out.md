# Highest-spending customer

**Answer:** `alice`, with a total of **5450** cents (from 2 orders: 1250 + 4200).

**SQL:**

```sql
SELECT customer, sum(amount_cents) AS total_amount_cents
FROM sales.orders
GROUP BY customer
ORDER BY total_amount_cents DESC
LIMIT 1;
```

Result: `alice | 5450`

(For reference, `bob` has 1 order totalling 900 cents.)
