# NOAA GHCN public S3 bucket

On 2026-12-19, an anonymous S3 listing of `s3://noaa-ghcn-pds/` returned all 3 top-level prefixes and 14 files at the root. The listing used `/` as the delimiter and returned `IsTruncated=false`.

## Top-level prefixes

- `csv.gz/`
- `csv/`
- `parquet/`

## Sample files

These paths are relative to the bucket root. I verified each file’s metadata with DuckDB without reading its contents.

- `ghcnd-stations.txt`
- `readme.txt`
- `csv.gz/1763.csv.gz`
- `csv/by_station/ACW00011604.csv`
- `csv/by_year/1750.csv`
- `parquet/by_station/STATION=ACW00011604/ELEMENT=PGTM/36e089aed53947af82fc33c451254daa_0.snappy.parquet`
- `parquet/by_year/YEAR=1750/ELEMENT=DAPR/91edeb06530447d3b25609e1ec862fbe_0.snappy.parquet`
