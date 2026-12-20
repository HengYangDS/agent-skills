# Closest pair in `places.csv`

**Paris and Versailles** are approximately **17.424 km** apart along the WGS84 ellipsoid.

## DuckDB Spatial SQL

```sql
LOAD spatial;
SET geometry_always_xy = true;

WITH places AS (
    SELECT name, ST_Point(lon, lat)::POINT_2D AS pt
    FROM 'places.csv'
)
SELECT a.name AS place_1, b.name AS place_2,
       ST_Distance_Spheroid(a.pt, b.pt) / 1000 AS distance_km
FROM places AS a
JOIN places AS b ON a.name < b.name
ORDER BY distance_km
LIMIT 1;
```

## Query result

| place_1 | place_2    |        distance_km |
| ------- | ---------- | -----------------: |
| Paris   | Versailles | 17.424145604042607 |
