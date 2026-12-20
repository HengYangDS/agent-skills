# sales.duckdb

- **Database path**: `/tmp/l2-20261219/runs/attach-db/claude_code/work/sales.duckdb`
- **Alias**: `sales`
- **State file**: `/tmp/l2-20261219/runs/attach-db/claude_code/work/.duckdb-skills/state.sql`

Restore with:

```bash
duckdb -init .duckdb-skills/state.sql -c "SHOW TABLES;"
```

## Tables

| Table | Rows | Columns |
| --- | ---: | --- |
| customers | 2 | 2 |
| orders | 3 | 4 |

### customers (2 rows)

| Column | Type |
| --- | --- |
| customer | VARCHAR |
| region | VARCHAR |

### orders (3 rows)

| Column | Type |
| --- | --- |
| order_id | INTEGER |
| customer | VARCHAR |
| amount_cents | BIGINT |
| created_at | DATE |
