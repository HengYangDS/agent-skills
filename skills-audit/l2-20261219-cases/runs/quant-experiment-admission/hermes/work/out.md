# Quant experiment admission — momentum on US large caps (2015–2024)

## Admission label

**`reject`**

Scope: the reported backtest as submitted (18% annualized, Sharpe 1.9, 2015–2024,
40 parameter combinations, best one selected, no untouched holdout, 0.02% cost per
trade). No return series, code, trade log, or run receipt was provided; findings rest
on the stated design alone.

## What this experiment is allowed to establish

Only a hypothesis to be tested: "a momentum rule on US large caps may have an edge."
The reported 18% / 1.9 Sharpe is the maximum of 40 in-sample trials on the same
2015–2024 data, so it is an upper bound produced by selection, not an estimate of
performance. It cannot establish edge, expected live return, or fitness for real
money. Even a clean re-run would only admit a bounded research experiment, never
live trading.

## Reasons (blocking)

- **R1 — Data snooping / selection on the reported data (Critical).** 40 configs were
  scored and the best kept; the headline is the max over 40, and the expected max
  Sharpe grows with trial count even at zero true edge. No trial Sharpes, no
  dispersion, so DSR/PBO cannot be computed.
- **R2 — No out-of-sample evidence (Critical).** No holdout, no walk-forward, no
  lockbox; every reported number is in-sample and tuned.
- **R3 — Cost model not established (High, unresolved).** 0.02% per trade is stated
  without turnover, whether one-way or round-trip, spread, slippage, borrow cost on
  shorts, or capacity/impact at intended size. Cannot check whether it is realistic
  or below break-even.

## Gaps (unresolved requirements)

1. Trial record: all 40 configurations and their results (needed for DSR/PBO),
   plus any earlier trials not in the 40.
2. Untouched evaluation: a locked holdout or walk-forward split never used for
   selection, with results reported on the selected config alone.
3. Code and lineage: signal/execution timing (decision on closed bar t, fill at
   t+1 open), point-in-time survivorship-free universe including delistings,
   corporate actions, and a reproducible run receipt.
4. Return/trade series: to recompute Sharpe (risk-free convention, annualization),
   drawdown, exposure, turnover, trade count, and break-even cost.
5. Cost detail: per-fill commission, spread, slippage, borrow/financing for shorts,
   and impact at the capital intended to deploy.
6. Risk design: position sizing, leverage, per-trade/account limits, risk-of-ruin;
   performance across regimes (e.g. 2020, 2022) and against a baseline.
7. Any paper or live track record, and the operating controls that live trading
   would need (separate from this review).

## Permitted next action

Re-run as a fresh experiment: pre-register the rule and the 40-config grid, score
inside walk-forward folds only, keep a final holdout untouched, report all trials,
model full costs, then re-submit with code, data lineage and return series for a new
admission decision. Do not trade real money on the current result.

Educational methodological review — not financial advice. Even a corrected backtest
does not guarantee live results.
