# sales.duckdb

- Database: `/private/tmp/l2-20261219/runs/attach-db/hermes/work/sales.duckdb` (DuckDB v2.0.1)
- Alias: `sales`
- State file: `.duckdb-skills/state.sql` (in the project directory)
- Query with: `duckdb -init .duckdb-skills/state.sql -c "<SQL>"`

## Tables

| Table       | Columns | Rows |
| ----------- | ------- | ---- |
| `customers` | 2       | 2    |
| `orders`    | 4       | 3    |

### customers (2 rows)

| Column     | Type    | Nullable |
| ---------- | ------- | -------- |
| `customer` | VARCHAR | yes      |
| `region`   | VARCHAR | yes      |

### orders (3 rows)

| Column         | Type    | Nullable |
| -------------- | ------- | -------- |
| `order_id`     | INTEGER | yes      |
| `customer`     | VARCHAR | yes      |
| `amount_cents` | BIGINT  | yes      |
| `created_at`   | DATE    | yes      |

Both tables are in the `main` schema. There are no views, and no primary or foreign keys are declared.
