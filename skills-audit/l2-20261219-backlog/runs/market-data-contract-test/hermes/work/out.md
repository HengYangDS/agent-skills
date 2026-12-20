# OHLCV Contract Validation Report

**Verdict: fail**

Checked files:

- `data/prices.csv` — 6 data rows; SHA-256 `86e74b5112f2c804f152ddd4e456b4d3303f4808e52c0311f6aa84d0ad27fff8`
- `data/manifest.json` — SHA-256 `7ceb1555388c73c2292dd2374339e1a2847b893427b30deb1200f42f47619d56`

Manifest contract: symbols `AAPL`, `MSFT`; interval `1d`; timezone `UTC`; adjustment `split_adjusted`; range `2026-12-01` to `2026-12-05` (weekdays: 2026-12-01 Tue, 2026-12-02 Wed, 2026-12-03 Thu, 2026-12-04 Fri; 2026-12-05 is Saturday). Expected grid: 2 symbols × 4 sessions = 8 rows.

## Failed checks

| # | Check | Result | Coordinates / detail |
|---|-------|--------|----------------------|
| 1 | Duplicate `(symbol, session)` key | FAIL | `AAPL 2026-12-02`: CSV lines 3 and 4 are identical duplicate rows (open 191, high 193, low 190, close 192, adj_close 192, volume 1100000)¹ |
| 2 | Complete symbol-session grid | FAIL | Missing 3 of 8 expected pairs: `AAPL 2026-12-03`; `MSFT 2026-12-02`; `MSFT 2026-12-04`. Only 5 distinct pairs present |
| 3 | Positive prices | FAIL | CSV line 7, `MSFT 2026-12-03`: `open = -1.0` (≤ 0) |
| 4 | Volume ≥ 0 | FAIL | CSV line 7, `MSFT 2026-12-03`: `volume = -5` |
| 5 | OHLC invariant `low <= min(open, close)` | FAIL | CSV line 7, `MSFT 2026-12-03`: `low = 369.0` > `min(open, close) = -1.0`; direct consequence of the negative `open` in finding 3 |
| 6 | Adjusted-close basis `split_adjusted` | NEEDS_EVIDENCE | `adj_close` equals `close` in all 6 rows. The manifest supplies no split/corporate-action history, adjustment factor, or run receipt, so a split-adjusted claim cannot be confirmed or refuted from these inputs |
| 7 | Source / run-receipt reconciliation | NEEDS_EVIDENCE | The manifest declares no source, as-of time, or fallback flag, and no run receipt is present |

¹ CSV line numbers are 1-based counting the header as line 1.

## Checks that passed

- Required columns present: `symbol, date, open, high, low, close, adj_close, volume`.
- Timestamps parse and align to midnight UTC as declared; no row falls on a weekend (2026-12-05).
- No unexpected symbols or sessions outside the expected grid.
- Rows are ordered by `(symbol, date)`.
- No null, non-numeric, or non-finite values.
- OHLC invariants hold on all other rows; `high >= max(open, close)` holds on every row.

## Limits

- The expected grid is built from weekdays in the manifest range only; no exchange holiday calendar was supplied, so holidays within the range cannot be ruled out (none of the four weekdays is a US market holiday in this window).
- Contract validity does not admit any investment or live-trading claim.
