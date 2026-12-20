# Highest total amount_cents by customer

Database: `sales.duckdb`, attached read-only as `sales` through `.duckdb-skills/state.sql`.

## SQL

```sql
SELECT customer, total_amount_cents: sum(amount_cents)
FROM sales.orders
GROUP BY ALL
ORDER BY total_amount_cents DESC;
```

## Result

| customer | total_amount_cents |
| -------- | ------------------ |
| alice    | 5450               |
| bob      | 900                |

## Answer

**alice** has the highest total: **5450** amount_cents (1250 + 4200, from orders 1 and 3). There is no tie.
