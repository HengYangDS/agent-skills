# Reading Hive-partitioned Parquet in DuckDB

Source: DuckDB documentation, version 2.0, "Hive Partitioning"
(<https://duckdb.org/docs/2.0/data/partitioning/hive_partitioning>), read from
the official docs search index on 2026-12-19.

## Layout

Hive partitioning splits a table into files grouped in folders named
`key=value`; the folder name gives the value of the partition key:

```text
orders
├── year=2021
│    ├── month=1
│    │   ├── file1.parquet
│    │   └── file2.parquet
│    └── month=2
│        └── file3.parquet
└── year=2022
     ├── month=11
     │   ├── file4.parquet
     │   └── file5.parquet
     └── month=12
         └── file6.parquet
```

## Reading it

```sql
SELECT *
FROM read_parquet('orders/*/*/*.parquet', hive_partitioning = true);
```

## What `hive_partitioning` does

- `hive_partitioning = true`: DuckDB reads the values of the partition columns
  (`year`, `month`) from the directory names and adds them as columns to the
  result.
- `hive_partitioning = false`: the partition columns are left out; only the
  columns stored inside the Parquet files are returned.
- Default (not set): DuckDB auto-detects. It looks at the folder names for a
  `key=value` pattern and turns the flag on when it finds one. Set it
  explicitly to override the detection.

With the flag on, filters on partition keys are pushed down, so DuckDB skips
files it does not need. This query reads only `year=2022/month=11/*`:

```sql
SELECT *
FROM read_parquet('orders/*/*/*.parquet', hive_partitioning = true)
WHERE year = 2022
  AND month = 11;
```

## Partition column types

`DATE`, `TIMESTAMP` and `BIGINT` are auto-detected for partition values
(turn this off with `hive_types_autocast = 0`). To set types explicitly, use
`hive_types`:

```sql
SELECT *
FROM read_parquet(
    'dir/**/*.parquet',
    hive_partitioning = true,
    hive_types = {'release': 'DATE', 'orders': 'BIGINT'}
);
```

A SQL `NULL` partition value is stored as the directory
`key=__HIVE_DEFAULT_PARTITION__` and read back as `NULL`.

## Writing a Hive-partitioned dataset

```sql
COPY orders TO 'orders' (FORMAT parquet, PARTITION_BY (year, month));
```
