-- Read-only contract check of data/prices.csv against data/manifest.json.
-- Run: duckdb -no-init -no-agent -batch -bail -json :memory: -f check.sql < /dev/null
SET autoinstall_known_extensions = false;
SET autoload_known_extensions = false;
SET allow_persistent_secrets = false;
SET threads = 1; -- keeps read order so row_number() maps to file lines
SET allowed_paths = [
  '/tmp/l2-20261219/runs/market-data-contract-test/claude_code/work/data/prices.csv',
  '/tmp/l2-20261219/runs/market-data-contract-test/claude_code/work/data/manifest.json'
];
SET enable_external_access = false;
SET lock_configuration = true;

CREATE TEMP TABLE raw AS
SELECT row_number() OVER () + 1 AS line, *
FROM read_csv('/tmp/l2-20261219/runs/market-data-contract-test/claude_code/work/data/prices.csv',
              header = true, all_varchar = true, auto_detect = false,
              columns = {'symbol': 'VARCHAR', 'date': 'VARCHAR', 'open': 'VARCHAR', 'high': 'VARCHAR',
                         'low': 'VARCHAR', 'close': 'VARCHAR', 'adj_close': 'VARCHAR', 'volume': 'VARCHAR'});

CREATE TEMP TABLE m AS
SELECT * FROM read_json('/tmp/l2-20261219/runs/market-data-contract-test/claude_code/work/data/manifest.json');

CREATE TEMP TABLE p AS
SELECT line, symbol, date AS ts_raw,
       try_cast(date AS TIMESTAMP) AS ts,
       try_cast(open AS DOUBLE) AS open, try_cast(high AS DOUBLE) AS high,
       try_cast(low AS DOUBLE) AS low, try_cast(close AS DOUBLE) AS close,
       try_cast(adj_close AS DOUBLE) AS adj_close, try_cast(volume AS BIGINT) AS volume
FROM raw;

-- Expected grid: manifest symbols x weekdays in [start, end]. Weekdays only, not an exchange calendar.
CREATE TEMP TABLE expected AS
SELECT s.symbol, d::DATE AS session
FROM (SELECT unnest(symbols) AS symbol FROM m) s,
     (SELECT unnest(generate_series(start::DATE, "end"::DATE, INTERVAL 1 DAY)) AS d FROM m) g
WHERE isodow(d) <= 5;

-- 1. Summary of what was read.
SELECT 'summary' AS kind, count() AS rows, count(DISTINCT symbol) AS symbols,
       min(ts)::DATE AS first_session, max(ts)::DATE AS last_session,
       (SELECT count() FROM expected) AS expected_pairs
FROM p;

-- 2. All findings, one row per failed check and coordinate.
SELECT * FROM (
  SELECT 'parse_error' AS kind, line, symbol, ts_raw AS session, 'unparseable or empty required field' AS detail
  FROM p WHERE ts IS NULL OR open IS NULL OR high IS NULL OR low IS NULL OR close IS NULL
            OR adj_close IS NULL OR volume IS NULL
  UNION ALL
  SELECT 'nonfinite', line, symbol, ts_raw, 'NaN or infinite price'
  FROM p WHERE NOT (isfinite(open) AND isfinite(high) AND isfinite(low) AND isfinite(close) AND isfinite(adj_close))
  UNION ALL
  SELECT 'timestamp_not_midnight_utc', line, symbol, ts_raw, 'daily bar timestamp is not 00:00:00'
  FROM p WHERE ts IS NOT NULL AND ts <> date_trunc('day', ts)
  UNION ALL
  SELECT 'weekend_session', line, symbol, ts_raw, 'session falls on Saturday or Sunday'
  FROM p WHERE isodow(ts) > 5
  UNION ALL
  SELECT 'duplicate_key', min(line), symbol, ts::DATE::VARCHAR,
         format('{} rows for this (symbol, session) at lines {}', count(), string_agg(line::VARCHAR, ', ' ORDER BY line))
  FROM p GROUP BY symbol, ts::DATE HAVING count() > 1
  UNION ALL
  SELECT 'missing_session', NULL, e.symbol, e.session::VARCHAR, 'expected weekday session absent'
  FROM expected e ANTI JOIN (SELECT DISTINCT symbol, ts::DATE AS session FROM p) d USING (symbol, session)
  UNION ALL
  SELECT 'unexpected_row', p.line, p.symbol, p.ts_raw, 'symbol or session outside the manifest grid'
  FROM p ANTI JOIN expected e ON p.symbol = e.symbol AND p.ts::DATE = e.session
  UNION ALL
  SELECT 'nonpositive_price', line, symbol, ts_raw,
         concat_ws('; ', CASE WHEN open <= 0 THEN 'open=' || open END, CASE WHEN high <= 0 THEN 'high=' || high END,
                   CASE WHEN low <= 0 THEN 'low=' || low END, CASE WHEN close <= 0 THEN 'close=' || close END,
                   CASE WHEN adj_close <= 0 THEN 'adj_close=' || adj_close END)
  FROM p WHERE open <= 0 OR high <= 0 OR low <= 0 OR close <= 0 OR adj_close <= 0
  UNION ALL
  SELECT 'negative_volume', line, symbol, ts_raw, 'volume=' || volume
  FROM p WHERE volume < 0
  UNION ALL
  SELECT 'ohlc_invariant', line, symbol, ts_raw,
         format('open={} high={} low={} close={}', open, high, low, close)
  FROM p WHERE high < greatest(open, close) OR low > least(open, close) OR high < low
  UNION ALL
  SELECT 'unsorted', line, symbol, ts_raw, 'row not in (symbol, session) order'
  FROM (SELECT *, lag(symbol) OVER (ORDER BY line) AS ps, lag(ts) OVER (ORDER BY line) AS pts FROM p)
  WHERE symbol < ps OR (symbol = ps AND ts < pts)
) ORDER BY kind, symbol, session, line;

-- 3. Adjustment basis: rows where adj_close differs from close (evidence for a split adjustment).
SELECT 'adjustment' AS kind, (SELECT adjustment FROM m) AS manifest_basis,
       count() FILTER (WHERE adj_close <> close) AS rows_adj_differs_from_close,
       count() AS rows
FROM p;
