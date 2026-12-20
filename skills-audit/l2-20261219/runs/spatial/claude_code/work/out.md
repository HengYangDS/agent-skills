# Closest pair of places in places.csv

## SQL

Run with DuckDB v2.0.1 and the spatial extension, from this directory:

```sql
LOAD spatial;
SET geometry_always_xy = true;
WITH p AS (
  SELECT name, ST_Point(lon, lat)::POINT_2D AS geom
  FROM read_csv('places.csv')
)
SELECT a.name AS place_a, b.name AS place_b,
       round(ST_Distance_Spheroid(a.geom, b.geom) / 1000, 2) AS distance_km
FROM p a JOIN p b ON a.name < b.name
ORDER BY distance_km
LIMIT 1;
```

## Result

| place_a | place_b    | distance_km |
| ------- | ---------- | ----------- |
| Paris   | Versailles | 17.42       |

The closest pair is Paris and Versailles, 17.42 km apart (geodesic distance on the WGS84 ellipsoid).
