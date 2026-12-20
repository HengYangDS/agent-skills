`alice` has the highest order total at **5,450 cents**.

```sql
SELECT customer, SUM(amount_cents) AS total_cents
FROM sales.orders
GROUP BY customer
ORDER BY total_cents DESC
LIMIT 1;
```
