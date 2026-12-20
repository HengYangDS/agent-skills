# Reading Hive-partitioned Parquet files in DuckDB

To read one file, pass its path to `read_parquet` and enable Hive partitioning.

```sql
SELECT *
FROM read_parquet('orders/year=2022/month=11/file4.parquet', hive_partitioning = true);
```

With `hive_partitioning = true`, DuckDB reads `key=value` directory names as partition columns. Each row from this file gets `year = 2022` and `month = 11`, even if the Parquet file stores neither column. DuckDB detects this layout automatically when you omit the option. Set it to `false` to ignore the directory names.

To query across partitions, use a wildcard for each directory level. Filtering on the partition columns lets DuckDB skip files outside November 2022.

```sql
SELECT *
FROM read_parquet('orders/*/*/*.parquet', hive_partitioning = true)
WHERE year = 2022 AND month = 11;
```

See [Hive Partitioning in the DuckDB documentation](https://duckdb.org/docs/2.0/data/partitioning/hive_partitioning).
