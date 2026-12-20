# Top customer by order amount

SQL run against `sales.duckdb`:

```sql
SELECT customer, SUM(amount_cents) AS total
FROM orders
GROUP BY customer
ORDER BY total DESC
LIMIT 1;
```

Answer: **alice**, total **5450 cents** (the only other customer, bob, is 900 cents; 3 rows in `orders`, no NULL customers or amounts).
