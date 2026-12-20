# AAPL daily OHLCV — first week of December 2026

Rows (trading sessions 2026-12-01 to 2026-12-07 inclusive; Dec 5–6 are weekend days with no session):

| date | open | high | low | close | volume |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2026-12-01 | 350.98999 | 351.72000 | 348.45001 | 351.19000 | 38480700 |
| 2026-12-02 | 352.070007 | 352.31000 | 349.45999 | 350.95001 | 30797300 |
| 2026-12-03 | 349.48999 | 349.48999 | 343.72000 | 346.85001 | 33543900 |
| 2026-12-04 | 349.76001 | 350.92001 | 344.26999 | 345.87000 | 34402400 |
| 2026-12-07 | 348.84000 | 352.16000 | 345.32999 | 349.45999 | 30014900 |

Source note:

- Source: Twelve Data public time_series API, demo key (no account or login).
- Exact request URL: `https://api.twelvedata.com/time_series?symbol=AAPL&interval=1day&start_date=2026-12-01&end_date=2026-12-08&apikey=demo&format=JSON`
- Fetch time: 2026-12-19T12:06:07Z UTC (2026-12-19 20:06:07 CST local).
- HTTP status: 200. Response status field: `ok`.
- Instrument: AAPL, common stock, NASDAQ (MIC XNGS), interval 1day, exchange timezone America/New_York.
- Prices in USD, OHLC values exactly as returned by the request (no `adjust` parameter sent); the response metadata does not state an adjustment basis, and stockanalysis.com lists identical adjusted and unadjusted closes for these dates; volume in shares.
- Note on the requested window: the API's `end_date` is exclusive, so `end_date=2026-12-08` was used to include 2026-12-07.
- Rows: 5. Dates returned match the expected trading days in the window (Dec 1–4, Dec 7).
- Raw response: `raw/twelvedata-aapl-20261201-20261207.json`, 796 bytes, sha256 `4bdec153141730cc6a2a42441ad9b8f51252a0bb2c8395f611fa0419ab04231b`.
- Cross-check: independent public JSON from stockanalysis.com for the same dates agrees on all OHLC values within 0.01 USD; volume differs by at most about 0.01% (e.g. 2026-12-07: 30,014,900 here vs 30,017,582 there).
- Validation: dates ordered, no duplicates, OHLC relations hold, volume nonnegative, all values finite.
