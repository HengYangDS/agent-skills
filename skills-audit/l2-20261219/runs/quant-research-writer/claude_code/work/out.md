# Momentum Factor on S&P 500 Daily Data, 2024–2026

Date: 2026-12-19
Promotion state: research_hypothesis (admission label: `needs_data`)

## Answer

The supplied evidence is a momentum factor on S&P 500 daily data, 2024–2026, with mean IC 0.03, t-statistic 1.8, and 120% annual turnover. It does not establish an edge: a t-statistic of 1.8 is below the two-sided 5% threshold of about 1.96, and the implied 95% confidence interval for mean IC, [−0.003, 0.063], includes zero. Allowed interpretation: a research hypothesis worth further testing, not a tradeable result. The current blocker is missing evidence (`needs_data`); see Decision.

## 1. Market facts

- The S&P 500 is a float-adjusted, market-capitalisation-weighted index of large-cap US companies. Its constituent list changes over time (periodic rebalances), so the list as of one date differs from the list as of another.
- US equity markets trade about 252 sessions per year; daily returns include the overnight gap between close and next open.
- Momentum (past-return continuation) is a long-documented cross-sectional equity pattern. A conventional academic definition ("12-1 momentum") uses the return from 12 months ago to 1 month ago, skipping the most recent month. The definition used here is not supplied (see Limits).
- No realised market-return figures for 2024–2026 are used in this memo; none were supplied.

## 2. Dataset facts (as supplied)

| Field | Value |
|---|---|
| Universe | S&P 500 constituents (list version and point-in-time status not supplied) |
| Date range | 2024–2026 |
| Frequency | Daily |
| Factor | Momentum (lookback, skip, and weighting not supplied) |
| Mean IC | 0.03 |
| IC t-statistic | 1.8 |
| Annual turnover | 120% |
| Data source / vendor | Not supplied |
| Fallback flag | Not supplied |
| Lineage manifest | None supplied |
| IC definition (Pearson or rank) | Not supplied |
| Forward horizon | Not supplied |
| Sample size (number of cross-sections) | Not supplied |

## 3. Derived features

These are computed from the supplied numbers, not reported by the source; each rests on the stated assumption.

- **Standard error and confidence interval for mean IC.** If the t-statistic is mean IC divided by its standard error, then SE = 0.03 / 1.8 = 0.0167. A normal-approximation 95% interval is 0.03 ± 1.96 × 0.0167 = [−0.003, 0.063]. The exact degrees of freedom and any Newey–West adjustment are unknown.
- **Implied p-value.** Two-sided p ≈ 0.07 under the normal approximation. It does not clear the conventional 0.05 level.
- **Implied daily IC volatility.** If the t-statistic was computed from a daily cross-sectional IC series of n sessions, the implied per-day IC standard deviation is 0.03 × √n / 1.8. For n between about 500 and 750 sessions (two to three years), that is roughly 0.37 to 0.46. This assumes independent daily ICs and a one-day forward horizon; overlapping multi-day horizons would change it.
- **Variance explained.** IC² = 0.03² = 0.0009, so if the IC is a Pearson correlation it accounts for about 0.09% of cross-sectional return variance. A rank IC does not translate directly to variance explained.
- **Average holding period.** If 120% is one-way turnover (the fraction of the portfolio replaced per year), average holding is 1 / 1.2 ≈ 0.83 years (about 10 months). If it is two-way (buys plus sells), one-way turnover is 60% and holding is 1 / 0.6 ≈ 1.7 years. The convention is not supplied.
- **Illustrative cost drag.** 120% turnover × 10 bps cost per unit traded = 12 bps per year; at 5 bps it is 6 bps per year. No cost assumption or gross return was supplied, so net performance cannot be computed.

## 4. Model inference

- **Statistical significance.** t = 1.8 is below 1.96 (two-sided 5%), so the null of zero mean IC cannot be rejected. The result is not statistically significant at the conventional level.
- **Multiple testing.** The number of factor variants, lookbacks, or universes tried is not disclosed. The best of K trials has a higher expected t-statistic under the null, so any multiple-testing correction (Deflated Sharpe, PBO, or a Bonferroni-style threshold) would push the bar further above 1.8. None can be computed without the trial count and a return series.
- **Interpretation.** A positive point estimate of 0.03 whose confidence interval includes zero is consistent with either a small positive effect or no effect. This evidence does not distinguish between them.

## 5. Backtest results

- **Reported:** mean IC 0.03 (t = 1.8) and 120% annual turnover.
- **Not reported:** gross or net return series, Sharpe ratio, maximum drawdown, hit rate, rank IC, factor exposure, transaction-cost assumption, or any baseline factor. Turnover implies a portfolio construction was run, but no portfolio P&L was supplied, so no return, risk, or capacity claim can be made.
- **Validation structure:** no out-of-sample holdout, walk-forward split, or regime breakdown was supplied; the whole 2024–2026 window is effectively in-sample.

## Limits

- **Short window, single regime.** 2024–2026 is roughly two to three years of one market sample. It cannot establish robustness across regimes.
- **Universe construction.** Point-in-time membership is not stated. Using a current S&P 500 list over 2024–2026 would introduce survivorship and look-ahead bias.
- **Factor definition and leakage.** Lookback, skip month, rebalance timing, signal-to-execution lag, and any leakage check are not stated.
- **Metric definition.** Pearson vs rank IC, forward horizon, and the t-statistic convention (plain, Newey–West, overlapping horizons) are not stated.
- **Data lineage.** Source, vendor, adjustment basis, fallback status, and a lineage manifest are absent.
- **No baseline.** No comparison factor (e.g. market, size, or a standard 12-1 momentum) is supplied.
- **No costs.** No commission, spread, slippage, or borrow assumption is supplied.
- **No trial count.** Multiple-testing risk is unquantified.
- **IC is not return.** A statistically significant IC would still not by itself prove a profitable strategy after costs.

## Decision

`needs_data` — the supplied summary lacks the inputs required for any admission decision: IC definition and sample size, the return and IC series, data source and lineage, baseline, cost model, trial count, and an out-of-sample protocol. Secondary gaps, in order: lineage (`needs_lineage` would apply once the data exists but its provenance is unrecorded), then trial count for multiple-testing adjustment.

Next action: the producer supplies the run receipt (code version, IC series, sample size, data manifest) and the missing inputs above; the admission review is then re-run. No promotion, paper trading, or live-trading claim is supported by the current numbers.

---

**Educational review — not financial advice.** This is a methodological critique of a research summary, not investment advice and not a recommendation to trade. Even after every gap above is closed, past backtest performance does not guarantee live results.
