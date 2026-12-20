# Sales database

DuckDB loads `.duckdb-skills/state.sql` to attach [sales.duckdb](./sales.duckdb) as `sales` and select it as the active database. Both tables are in the `main` schema.

| Table       | Rows | Column count | Columns in table order                                                           |
| ----------- | ---: | -----------: | -------------------------------------------------------------------------------- |
| `customers` |    2 |            2 | `customer VARCHAR`, `region VARCHAR`                                             |
| `orders`    |    3 |            4 | `order_id INTEGER`, `customer VARCHAR`, `amount_cents BIGINT`, `created_at DATE` |

I verified the row counts with `COUNT(*)` after loading the saved session. All six columns allow nulls.

## Query from the project directory

```sh
duckdb -init .duckdb-skills/state.sql -c "SELECT count(*) FROM orders;"
```

The [session file](./.duckdb-skills/state.sql) uses the absolute path `/private/tmp/l2-20261219/runs/attach-db/codex/work/sales.duckdb`. If you move the folder, update that path before running a query.
