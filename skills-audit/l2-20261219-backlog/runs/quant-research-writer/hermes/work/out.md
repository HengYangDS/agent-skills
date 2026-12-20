# Momentum Factor — Short Research Memo

Date: 2026-12-19
Status: research hypothesis only; not a trading or investment claim.

## 1. Market facts

- Universe: S&P 500 constituents, US large-cap equities.
- Frequency: daily.
- Observation window: calendar years 2024–2026.

## 2. Dataset facts

- Instrument: S&P 500 daily prices/returns, 2024-01-01 to 2026-12-31 (as given; the exact last trading day and whether the 2026 tail is complete are not stated).
- Data source, vendor, and whether the panel is point-in-time with delisted names are not stated.
- ~2 to 3 years of daily data: roughly 500–750 trading days depending on how the 2026 end is cut.

## 3. Derived features

- Momentum factor: built from past returns of each name; lookback window, skip period, and cross-sectional normalisation (rank/z-score) are not stated.
- Mean IC = 0.03. Whether this is a daily cross-sectional Spearman/Pearson IC and whether the sign is constrained are not stated.
- t-statistic of the mean IC = 1.8.
- Annual turnover = 120%.

## 4. Model inference

- With t = 1.8, the mean IC is not statistically significant at the conventional 5% two-sided level (|t| would need ≈ 1.96; p ≈ 0.07 under a normal approximation, my calculation). It is weak evidence at best.
- 120% annual turnover means a large fraction of the book is replaced each year — roughly a 10-month average holding period if turnover is measured one-way on the portfolio's market value. Convention is unstated.
- No cost model is given. At 120% turnover, every 10 bps of one-way cost removes ~12 bps of annual return; the memo cannot say whether the factor survives costs because gross return is not reported.

## 5. Backtest results

| Metric | Value |
|---|---|
| Mean IC | 0.03 |
| t-statistic | 1.8 |
| Annual turnover | 120% |

- Reported figures are the factor's predictive diagnostics, not a portfolio backtest: no Sharpe, drawdown, excess return, benchmark baseline, or transaction-cost-adjusted return is provided.
- No baseline (e.g. buy-and-hold S&P 500 or a random factor) is given.

## 6. Limits

- Statistical significance: t = 1.8 is below the 5% threshold; a single short sample cannot distinguish the factor from noise.
- Sample: ~2–3 years of one market regime is too short to establish persistence.
- Data lineage unknown: source, survivorship handling, point-in-time composition, and price adjustment method are unstated.
- No leakage check was reported for the momentum window.
- Turnover is high and no cost or capacity analysis exists, so net-of-cost value is unproven.
- Multiple-testing: number of factors/variants tried is unknown; a t of 1.8 is easily obtained by chance.
- The universe is large caps only; conclusions do not extend to other segments.

## Decision and next steps

Decision: needs_lineage / research hypothesis — do not promote.

Next: specify data source and point-in-time rules; report rank IC and IC by year; add a cost model at the stated turnover; test across more history and a baseline.
