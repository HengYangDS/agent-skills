# AAPL daily OHLCV, first week of December 2026

Trading days covered: 2026-12-01 (Tue) to 2026-12-04 (Fri). December 2026 starts on a Tuesday, so the first week has four
weekday sessions. 2026-12-07 (Mon) begins the second week and is not included.

## Rows

| date       | open    | high     | low    | close  | adjusted_close | volume   |
| ---------- | ------- | -------- | ------ | ------ | -------------- | -------- |
| 2026-12-01 | 350.985 | 351.72   | 348.45 | 351.19 | 351.19         | 38480745 |
| 2026-12-02 | 352.07  | 352.305  | 349.46 | 350.95 | 350.95         | 30797279 |
| 2026-12-03 | 349.485 | 349.485  | 343.72 | 346.85 | 346.85         | 33543945 |
| 2026-12-04 | 349.76  | 350.9199 | 344.27 | 345.87 | 345.87         | 34402411 |

These values are copied byte-for-byte from `eodhd_raw.json`. Nothing was rounded, filled or repaired.

## Source note

- Source: EOD Historical Data (EODHD), end-of-day API, ticker `AAPL.US`, daily period.
- Exact URL: `https://eodhd.com/api/eod/AAPL.US?api_token=demo&fmt=json&from=2026-12-01&to=2026-12-04&period=d`
- Fetch time: 2026-12-19T04:07:43Z (2026-12-19 12:07:43 +08:00), recorded immediately before the request. The server's
  `Date` header reads `Sat, 19 Dec 2026 04:07:44 GMT`.
- HTTP status: 200, `Content-Type: application/json`, 487 bytes. Rate-limit headers read `X-RateLimit-Limit: 1200` and
  `X-RateLimit-Remaining: 1071`.
- Raw file: `eodhd_raw.json`, sha256 `42d14cdcd96b4be4b338f46c416bcf6217093f063092c82b08d1bf2267e5841f`. The response
  headers are in `eodhd.headers`.
- Login: none. `api_token=demo` is EODHD's published demo token, not a personal key, and no account was created. The
  documentation page `https://eodhd.com/financial-apis/api-for-historical-data-and-volumes`, read at
  2026-12-19T04:08Z, says: "No signup DEMO key ... Pass demo as your API token", valid for six tickers including AAPL.US.
- Terms: the data comes from a commercial vendor's demo access. EODHD's redistribution terms were not read, so the right
  to republish these rows is unverified.

## Data definitions

- Prices: USD per share. The currency is assumed from the U.S. listing; the response does not state it.
- Volume: shares, as reported by the source.
- Adjustment: according to the same EODHD page, `open`, `high`, `low` and `close` are raw prices "as traded — not
  adjusted", and `adjusted_close` is the vendor's adjusted close. Here `adjusted_close` equals `close` on every row. My
  reading is that no split or dividend went ex between these dates and the fetch; I did not check the corporate-action
  calendar to confirm it.
- Dates: exchange session dates for the U.S. listing. The response carries no timezone or venue field.
- As of: the vendor's history as served at the fetch time above. It is not a point-in-time vintage.

## Checks performed

- The response is JSON, not an HTML or error page. It has exactly the fields `date, open, high, low, close,
  adjusted_close, volume`.
- There are exactly 4 rows, dated 2026-12-01, 2026-12-02, 2026-12-03 and 2026-12-04, in ascending order with no duplicates.
  2026-12-01 to 2026-12-04 has no U.S. market holiday, so four sessions are expected.
- Every price and volume is a finite number, and every volume is a non-negative integer.
- On every row high >= max(open, close), low <= min(open, close) and high >= low. On 2026-12-03 open equals high
  (349.485). That is valid, and I left it as it is.
- Not done: no second source confirms these values, because every other source attempted below failed.

## Sources that failed (fallback = true)

EODHD was the fourth source attempted. The earlier attempts all failed, and their raw evidence is kept in this directory.

1. Stooq CSV: `https://stooq.com/q/d/l/?s=aapl.us&d1=20261201&d2=20261204&i=d`, at 2026-12-19T04:04:57Z. The server
   returned HTTP 200 but sent `text/html` holding a JavaScript proof-of-work browser check ("This site requires
   JavaScript to verify your browser") instead of CSV. That is bot detection, so I did not try to get past it. Raw:
   `stooq_raw.csv` (796 bytes of HTML, sha256 `03aa0529...4bc6`), with headers in `stooq.headers`.
2. Yahoo Finance chart API: the URL is in `yahoo.url` (`query1.finance.yahoo.com/v8/finance/chart/AAPL`, period1
   1796101200 = 2026-12-01 00:00 America/New_York, period2 1796446800 = 2026-12-05 00:00). At 2026-12-19T04:05:12Z it
   returned HTTP 429 with the body "Edge: Too Many Requests". One request to `query2` at 04:06:07Z also returned HTTP
   429 ("Too Many Requests"), and I made no more Yahoo requests. Raw: `yahoo_raw.json`, `yahoo2_raw.json`,
   `yahoo.headers`, `yahoo2.headers`.
3. Nasdaq historical API: the URL is in `nasdaq.url`. The first attempt, at about 04:06Z, failed with curl error 92
   (HTTP/2 stream not closed cleanly, no response). Its exact time was overwritten by the retry's. The HTTP/1.1 retry at
   2026-12-19T04:07:13Z timed out after 30 s with 0 bytes received (curl error 28). No HTTP status was received. The
   empty headers file from that retry was deleted.

## Manifest

| field                  | value                                                                                                           |
| ---------------------- | --------------------------------------------------------------------------------------------------------------- |
| source                 | EODHD end-of-day API (demo token)                                                                               |
| url_or_path            | `https://eodhd.com/api/eod/AAPL.US?api_token=demo&fmt=json&from=2026-12-01&to=2026-12-04&period=d`              |
| symbols                | AAPL.US                                                                                                         |
| date_start             | 2026-12-01                                                                                                      |
| date_end               | 2026-12-04                                                                                                      |
| interval               | 1 day                                                                                                           |
| as_of                  | 2026-12-19T04:07:43Z (vendor history at fetch time; not point-in-time)                                          |
| retrieval_time         | 2026-12-19T04:07:43Z                                                                                            |
| http_status            | 200                                                                                                             |
| rows                   | 4                                                                                                               |
| fallback               | true (primary Stooq: bot-check HTML; Yahoo: HTTP 429; Nasdaq: transport failure)                                |
| errors                 | none on the delivered source; primary failures listed above                                                     |
| license_or_terms_note  | public no-signup demo token documented by EODHD; redistribution terms not read                                  |
| adjustment             | OHLC raw as traded; `adjusted_close` vendor-adjusted (equal to close here)                                      |
| currency / volume unit | USD (assumed, not stated in the response) / shares                                                              |
| timezone               | U.S. exchange session dates (not stated in the response)                                                        |
| raw_identity           | `eodhd_raw.json` sha256 `42d14cdcd96b4be4b338f46c416bcf6217093f063092c82b08d1bf2267e5841f`                      |
| transformation         | none: the rows above are the raw JSON values reformatted as a table                                             |
