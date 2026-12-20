# Reading Hive-partitioned Parquet files in DuckDB

Source: DuckDB documentation, version 2.0, read from the official search index
(`https://duckdb.org/data/docs-search.duckdb`) on 2026-12-19:

- Hive Partitioning: <https://duckdb.org/docs/2.0/data/partitioning/hive_partitioning>
- Parquet `read_parquet` parameters: <https://duckdb.org/docs/2.0/data/parquet/overview#read_parquet-function>

## What Hive partitioning is

Hive partitioning splits a table into many files, organized into folders named
after **partition keys** in `key=value` form. The value of each key comes from
the folder name, not from the file contents. For example, a dataset partitioned
on `year` and `month`:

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

## How to read it

Pass a glob that reaches the files and set `hive_partitioning = true`:

```sql
SELECT *
FROM read_parquet('orders/*/*/*.parquet', hive_partitioning = true);
```

The result includes `year` and `month` as ordinary columns, read from the
directory names.

Filters on the partition keys are pushed down, so DuckDB skips files that cannot
match. This query reads only `file4.parquet` and `file5.parquet`:

```sql
SELECT *
FROM read_parquet('orders/*/*/*.parquet', hive_partitioning = true)
WHERE year = 2022
  AND month = 11;
```

## What the `hive_partitioning` setting does

`hive_partitioning` is a `BOOL` parameter of `read_parquet` (and the other file
readers). It controls whether DuckDB interprets the path as a Hive-partitioned
path:

- `true`: the partition keys in the folder names become columns of the result,
  and filters on them prune which files are read.
- `false`: the folder names are ignored; only the columns stored in the files are
  returned.
- Not set (the default): DuckDB auto-detects it. It looks at the folder names for
  a `key=value` pattern and, if it finds one, enables Hive partitioning
  automatically. Setting the parameter explicitly overrides the detection.

```sql
FROM read_parquet('orders/*/*/*.parquet', hive_partitioning = false); -- no year, month columns
FROM read_parquet('orders/*/*/*.parquet', hive_partitioning = true);  -- includes year, month columns
```

### Partition column types

Partition values are auto-cast to `DATE`, `TIMESTAMP` or `BIGINT` when they look
like one. To give the types yourself, use `hive_types`; to turn the
auto-detection off, set `hive_types_autocast = 0`:

```sql
SELECT *
FROM read_parquet(
    'dir/**/*.parquet',
    hive_partitioning = true,
    hive_types = {'release': 'DATE', 'orders': 'BIGINT'}
);
```

A SQL `NULL` partition value is stored as the folder name
`__HIVE_DEFAULT_PARTITION__` and read back as `NULL`.

### Writing a Hive-partitioned dataset

The matching write uses `PARTITION_BY` with `COPY`:

```sql
COPY orders TO 'orders' (FORMAT parquet, PARTITION_BY (year, month));
```

## Checked locally

On DuckDB v2.0.1 I wrote three rows with `PARTITION_BY (year, month)` and read
them back. With `hive_partitioning = true` the `WHERE year = 2022 AND month = 11`
query returned the one matching row with `year` and `month` as `BIGINT` columns.
With `hive_partitioning = false` only the `id` column came back. With the
parameter left out, auto-detection turned partitioning on and `year` and `month`
appeared.
