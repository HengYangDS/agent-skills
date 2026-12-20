# s3://noaa-ghcn-pds/ (NOAA GHCN-Daily)

Access succeeded anonymously; no error. Read on 2026-12-19 around 12:00 local time (UTC+8) with
`aws s3 ls --no-sign-request --region us-east-1` and DuckDB 2.0.1 (`httpfs`, no secret). Timestamps below
are local time (UTC+8) as the tools printed them.

## Top-level prefixes

| Prefix     | Second level                                                           |
| ---------- | ---------------------------------------------------------------------- |
| `csv/`     | `by_station/`, `by_year/`                                              |
| `csv.gz/`  | one gzipped CSV per year at its root (`1763.csv.gz`, `1764.csv.gz`, …) |
| `parquet/` | `by_station/STATION=<id>/ELEMENT=<code>/`, `by_year/YEAR=<yyyy>/ELEMENT=<code>/` (Hive partitions) |

## Top-level objects (14)

| Object                  | Bytes      | Last modified       |
| ----------------------- | ---------- | ------------------- |
| `ghcnd-countries.txt`   | 3,659      | 2023-02-04 06:32:30 |
| `ghcnd-inventory.txt`   | 36,417,418 | 2026-12-11 20:18:13 |
| `ghcnd-states.txt`      | 1,086      | 2023-02-04 06:32:29 |
| `ghcnd-stations.txt`    | 11,441,526 | 2026-12-11 20:18:12 |
| `ghcnd-version.txt`     | 270        | 2026-12-18 20:21:53 |
| `index.html`            | 37,683     | 2026-12-08 02:41:55 |
| `mingle-list.txt`       | 4,456,595  | 2025-04-01 23:20:10 |
| `readme-by_station.txt` | 1,210      | 2023-01-20 21:44:31 |
| `readme-by_year.txt`    | 1,106      | 2023-02-04 06:32:30 |
| `readme.txt`            | 29,587     | 2026-10-06 06:59:14 |
| `status-by_station.txt` | 173        | 2023-01-20 21:44:22 |
| `status-by_year.txt`    | 169        | 2023-01-20 22:40:22 |
| `status.txt`            | 38,016     | 2026-10-01 05:57:59 |
| `test.txt`              | 0          | 2023-02-04 06:32:29 |

## Sample file names

- `csv/by_station/ACW00011604.csv` (41,673 B), `csv/by_station/AE000041196.csv` (1,998,959 B)
- `csv/by_year/1750.csv` (11,608,918 B), `csv/by_year/1763.csv` (25,333 B)
- `csv.gz/1763.csv.gz` (3,358 B), `csv.gz/1770.csv.gz` (3,357 B)
- `parquet/by_year/YEAR=1763/ELEMENT=TMAX/fd4c505353d64761aeaa342ac9e06275_0.snappy.parquet` (7,694 B, 2,555 rows)
- Partition directories such as `parquet/by_station/STATION=ACW00011604/ELEMENT=PRCP/` and
  `parquet/by_year/YEAR=1763/ELEMENT=TMIN/`

## Parquet schema (from the sample file above)

`ID` varchar, `DATE` varchar, `DATA_VALUE` bigint, `M_FLAG`, `Q_FLAG` varchar, `S_FLAG` varchar, `OBS_TIME`,
`ELEMENT` varchar, `YEAR` bigint. `M_FLAG` and `OBS_TIME` were all null in that file, so DuckDB typed them `"null"`.

## Not checked

Only the first few entries of each prefix were listed; total object counts and sizes per prefix were not
measured. The schema was read from one 1763 file, and other years may type the flag columns differently.
