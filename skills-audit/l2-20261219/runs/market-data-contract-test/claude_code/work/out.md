# Market data contract report

**Verdict: fail**

Checked files (SHA-256, read 2026-12-19 from the work directory):

- `data/prices.csv` — `86e74b5112f2c804f152ddd4e456b4d3303f4808e52c0311f6aa84d0ad27fff8`
- `data/manifest.json` — `7ceb1555388c73c2292dd2374339e1a2847b893427b30deb1200f42f47619d56`

Contract taken from `data/manifest.json`: symbols AAPL, MSFT; interval 1d; timezone UTC; adjustment `split_adjusted`; interval 2026-12-01 to 2026-12-05. The expected grid is the 2 symbols × the 4 weekdays in that interval (Tue 12-01 through Fri 12-04; 12-05 is a Saturday), i.e. 8 symbol-session pairs. Delivered: 6 data rows, 2 symbols, sessions 2026-12-01 to 2026-12-04. Line numbers below count the header as line 1.

Checks were run with DuckDB v2.0.1 in memory, read-only, external access locked, values read as VARCHAR and parsed with `try_cast` so bad cells stay visible (query in `check.sql`).

## Failed checks

| Check | Symbol | Session | Coordinates | Finding |
| --- | --- | --- | --- | --- |
| Duplicate key | AAPL | 2026-12-02 | lines 3 and 4 | Two identical rows for the same (symbol, session). |
| Missing session | AAPL | 2026-12-03 | — | Expected weekday session absent. |
| Missing session | MSFT | 2026-12-02 | — | Expected weekday session absent. |
| Missing session | MSFT | 2026-12-04 | — | Expected weekday session absent. |
| Non-positive price | MSFT | 2026-12-03 | line 7 | `open = -1.0` (high 372.0, low 369.0, close 371.0, adj_close 371.0). |
| Negative volume | MSFT | 2026-12-03 | line 7 | `volume = -5`. |
| OHLC invariant | MSFT | 2026-12-03 | line 7 | `low` 369.0 is not ≤ `min(open, close)` = -1.0. This is a consequence of the negative `open`; the row's other prices are otherwise ordered. |

Coverage: 5 of the 8 expected symbol-session pairs are present (AAPL 12-01, 12-02, 12-04; MSFT 12-01, 12-03), 3 are missing, and one of the 5 present (MSFT 12-03) holds invalid values.

## Checks that passed

- Required columns present: `symbol, date, open, high, low, close, adj_close, volume`.
- Every value in every column parsed as a timestamp, finite number, or integer; no null, empty, NaN, or infinite value.
- All timestamps are midnight (`00:00:00`), consistent with a daily bar; no weekend sessions.
- Rows are sorted by (symbol, session).
- `high >= max(open, close)` and `high >= low` on every row.
- No symbol or session outside the manifest grid (no unexpected rows).
- No duplicate `(symbol, session)` other than the one listed.

## Unverified / limits

- **Adjustment basis not verified.** The manifest declares `split_adjusted`, but `adj_close` equals `close` on all 6 rows and no corporate-action or adjustment-factor history is supplied. That is consistent with "no split occurred" and equally consistent with an unadjusted file, so the basis cannot be confirmed from the delivered data. Verdict would remain `needs_evidence` on this point even if the row-level failures were fixed.
- **Calendar.** The expected grid uses weekdays only, as the task states; no exchange holiday calendar or listing/suspension rules were supplied. An official calendar could change the missing-session list.
- **Provenance.** The manifest carries no source, provider, fallback flag, as-of time, row count, or file hash, so those reconciliation items cannot be checked. The hashes above were computed from the delivered files only.
- **Timezone notation.** Timestamps are naive strings (`YYYY-MM-DD HH:MM:SS`) with no `Z`/offset; they are consistent with the declared UTC at midnight but not explicitly marked UTC.

## What was not done

Read-only check only: the file was not repaired, rows were not filled forward, and the duplicate was not dropped.
