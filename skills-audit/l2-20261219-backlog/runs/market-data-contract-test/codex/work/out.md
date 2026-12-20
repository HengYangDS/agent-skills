# OHLCV validation report

**Result: `fail`.** The CSV contains 6 rows but only 5 distinct symbol-session pairs out of 8 expected. One pair occurs twice, 3 are missing, and one MSFT row fails three value checks.

The manifest specifies AAPL and MSFT, daily (`1d`), from 2026-12-01 through 2026-12-05 inclusive. The requested weekday rule gives 2 symbols × 4 weekdays (December 1–4) = 8 pairs. December 5 was Saturday. I used the dates as written under the manifest's UTC declaration, without shifting timestamps or changing the data.

## Failed checks

CSV line numbers include the header as line 1.

| Check                     | Symbol | Session    | CSV line | Finding                                                             |
| ------------------------- | ------ | ---------- | -------- | ------------------------------------------------------------------- |
| Unique symbol and session | AAPL   | 2026-12-02 | 3, 4     | Two identical rows at `00:00:00`; expected one.                     |
| Weekday coverage          | AAPL   | 2026-12-03 | Missing  | Expected one row; found none.                                       |
| Weekday coverage          | MSFT   | 2026-12-02 | Missing  | Expected one row; found none.                                       |
| Weekday coverage          | MSFT   | 2026-12-04 | Missing  | Expected one row; found none.                                       |
| Positive prices           | MSFT   | 2026-12-03 | 7        | `open = -1.0`; required `open > 0`.                                 |
| Nonnegative volume        | MSFT   | 2026-12-03 | 7        | `volume = -5`; required `volume >= 0`.                              |
| OHLC range                | MSFT   | 2026-12-03 | 7        | `low = 369.0` exceeds `min(open, close) = min(-1.0, 371.0) = -1.0`. |

## Checks requiring evidence (`needs_evidence`)

- **UTC timestamps:** All 6 `date` values (lines 2–7) are midnight timestamps without `Z` or a UTC offset. The manifest declares `UTC`, but the values alone cannot confirm it. Explicit UTC timestamps or a source record confirming the timezone would resolve this.
- **Adjusted close:** The manifest declares `split_adjusted`. On all 6 rows, `adj_close` equals `close`. That is consistent with a factor of 1 but neither proves nor contradicts split adjustment. Verification requires applicable split factors or a verified split-adjusted reference series.

## Other checks and scope

All required columns are present. All timestamps parse, and all numeric fields are populated and finite. Sessions never move backward within a symbol. Both requested symbols appear, with no unexpected symbol-session pairs. All highs cover both open and close, and all other price and volume bounds hold.

Coverage uses weekdays, not an official exchange calendar. The manifest provides no source receipt, expected file hash, source row count, as-of time or fallback status. The hashes identify the files checked; they do not establish provenance.

## Inputs (SHA-256)

- `data/prices.csv`: `86e74b5112f2c804f152ddd4e456b4d3303f4808e52c0311f6aa84d0ad27fff8`
- `data/manifest.json`: `7ceb1555388c73c2292dd2374339e1a2847b893427b30deb1200f42f47619d56`
