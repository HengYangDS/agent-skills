# Closest pair of places in places.csv

## SQL (DuckDB v2.0.1, spatial extension)

```sql
LOAD spatial;
SET geometry_always_xy = true;
WITH p AS (
  SELECT name, ST_Point(lon, lat)::POINT_2D AS pt FROM read_csv('places.csv')
)
SELECT a.name AS place_a, b.name AS place_b,
       round(ST_Distance_Spheroid(a.pt, b.pt) / 1000, 3) AS distance_km
FROM p a JOIN p b ON a.name < b.name
ORDER BY distance_km
LIMIT 1;
```

## Result

| place_a | place_b    | distance_km |
| ------- | ---------- | ----------: |
| Paris   | Versailles |      17.424 |

The closest pair is Paris and Versailles, 17.424 km apart (WGS84 ellipsoid distance).
