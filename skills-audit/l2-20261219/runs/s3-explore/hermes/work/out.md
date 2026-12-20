# s3://noaa-ghcn-pds/ — listing findings

Accessed 2026-12-19 (CST) with `aws s3 ls --no-sign-request --region us-east-1`; anonymous HTTPS `ListBucketResult` also returned HTTP 200. Public read, no credentials needed.

## Top-level prefixes

- `csv/`
  - `csv/by_station/`
  - `csv/by_year/`
- `csv.gz/`
  - `csv.gz/by_station/`
  - `csv.gz/by_year/`
- `parquet/`
  - `parquet/by_station/` (Hive layout: `STATION=<id>/ELEMENT=<code>/…snappy.parquet`)
  - `parquet/by_year/` (Hive layout: `YEAR=<yyyy>/ELEMENT=<code>/…snappy.parquet`)

## Top-level objects (17 keys total at the root)

`ghcnd-countries.txt`, `ghcnd-inventory.txt`, `ghcnd-states.txt`, `ghcnd-stations.txt`, `ghcnd-version.txt`, `index.html`, `mingle-list.txt`, `readme-by_station.txt`, `readme-by_year.txt`, `readme.txt`, `status-by_station.txt`, `status-by_year.txt`, `status.txt`, `test.txt`

## Sample file names

- `csv/by_station/ACW00011604.csv`
- `csv/by_station/AE000041196.csv`
- `csv/by_year/1750.csv`
- `csv/by_year/1763.csv`
- `csv.gz/by_station/ACW00011604.csv.gz`
- `csv.gz/by_year/1763.csv.gz`
- `csv.gz/1763.csv.gz` (also flat files directly under `csv.gz/`)
- `parquet/by_year/YEAR=1763/ELEMENT=…` — e.g. `parquet/by_year/YEAR=1750/ELEMENT=DAPR/91edeb06530447d3b25609e1ec862fbe_0.snappy.parquet`
- `parquet/by_year/YEAR=2024/ELEMENT=ADPT/1470229695764bb185254ee23eac02bb_0.snappy.parquet`
- `parquet/by_station/STATION=ACW00011604/ELEMENT=PRCP/36e089aed53947af82fc33c451254daa_0.snappy.parquet`

## Notes

- `parquet/by_year/YEAR=1763/` and the `csv.gz/` root mix: `csv.gz/` has flat per-year files (`1763.csv.gz`) as well as `by_year/` and `by_station/` prefixes.
- Sizes range from 0 bytes (`test.txt`) to ~36 MB (`ghcnd-inventory.txt`).
