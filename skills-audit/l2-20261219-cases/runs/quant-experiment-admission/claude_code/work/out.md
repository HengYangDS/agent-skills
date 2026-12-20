# Quant experiment admission review — US large-cap momentum, 2015–2024

**Admission label: `reject`** (scope: the request to promote this backtest to live trading with real money)

**Educational methodological review — not financial advice.** This is a critique of what the
submitted experiment can establish, not investment advice and not a recommendation to trade.
Even after every gap below is fixed, past backtest performance does not guarantee live results.
No broker or account access, orders, fund movement, or live deployment is authorized or implied.

---

## 1. Submitted facts and experiment contract

| Field | Reported | Status |
|---|---|---|
| Strategy | Momentum on US large caps | Hypothesis not stated in falsifiable form (no rule, signal definition, ranking, rebalance schedule, holding period) |
| Window | 2015–2024 (10 years) | Single window; all reported performance is in-sample |
| Headline | 18% annualized, Sharpe 1.9 | Not verifiable: no return/trade series, no metric conventions (risk-free rate, annualization, gross vs net, drawdown, volatility, exposure) |
| Trials | 40 parameter combinations tested, best picked | Disclosed, but selection maximum is reported as if a single draw; per-trial Sharpes, dispersion, parameter count and any other tried variants are absent |
| Out-of-sample / holdout | None — "no untouched holdout" | Established hard validity failure |
| Costs | 0.02% per trade | Incomplete: per side or round trip, spread, slippage, commission, market impact, turnover, borrow/financing for shorts unstated |
| Universe / data | "US large caps" | Point-in-time membership, delisting returns, adjustments, data source/fallback, availability time unstated |
| Code / run identity | None supplied | Cannot confirm look-ahead, execution lag/fill, causal preprocessing, or reproduce the run |
| Capital / sizing / risk | Not stated | No leverage, margin, liquidation, stop rule, or risk-of-ruin analysis |
| Baseline | Not stated | No buy-and-hold, index, or simple momentum comparison |
| Live / paper record | None stated | Only an in-sample backtest |

**What the experiment is allowed to establish (as submitted):** at most that one momentum
configuration, chosen as the best of 40 trials on the same 2015–2024 US large-cap data under a
0.02%-per-trade cost assumption, produced an 18% annualized return and Sharpe 1.9 in that
in-sample run — assuming the missing code, data and lineage checks would confirm even that.
It is a retrospective in-sample maximum over a search, useful as a hypothesis generator. It
does **not** establish a market edge, an expected live return, production readiness, or
permission to trade real money. Per the publisher's evidence boundary, a file, dashboard or
successful simulation does not prove market edge or production readiness.

---

## 2. Findings summary

| ID | Issue | Severity | Where |
|---|---|---|---|
| F1 | Data-snooping / multiple testing: best of 40 configs selected on the reported window | Critical | Reported: "40 parameter combinations were tested and the best was picked" |
| F2 | No out-of-sample, walk-forward, or untouched holdout | Critical | Reported: "there is no untouched holdout" |
| F3 | Transaction-cost model incomplete (0.02%/trade only; spread, slippage, impact, turnover, borrow/financing unstated) | High | Reported cost assumption |
| F4 | Survivorship / point-in-time universe unestablished ("US large caps" definition absent) | High (Critical if built from current index membership) | Universe definition |
| F5 | Look-ahead / execution timing and fills unconfirmable (no code, no data) | Unresolved, code-level unverified | No code or run record supplied |
| F6 | Metric definitions and risk figures not recomputable (Sharpe convention, drawdown, volatility, trade count, exposure, turnover) | Medium | Headline metrics only |
| F7 | Regime dependence untested (2015–2024 single window, no regime breakdown) | Medium–High | Window choice |
| F8 | Position sizing, leverage, margin/liquidation, risk limits and stop rule absent | Unresolved safety gap | Not reported |
| F9 | Capacity / market impact vs intended capital unstated | Unresolved (High if size is material) | Not reported |
| F10 | Baseline absent (no buy-and-hold/index or simple-momentum comparison) | Medium | Not reported |
| F11 | Data/results lineage incomplete (source, fallback class, availability time, run identity) | Unresolved (`needs_lineage` / `needs_data` on their own) | No data manifest or run receipt |
| F12 | Trial population for DSR/PBO absent (only N = 40, no per-trial Sharpes or return distribution) | Medium (blocks the overfitting correction) | Reported trial count only |

Several gaps coexist. `reject` is the current next-action blocker because the stated setup
itself is an established validity failure (F1 + F2); the unresolved data, lineage and safety
items are listed so none is concealed behind the headline label.

---

## 3. Per-finding detail

### F1 — Data-snooping / multiple testing *(Critical)*
- **Evidence:** 40 parameter combinations were tested and the best was picked on the same
  2015–2024 data that produced the headline.
- **Impact:** The reported Sharpe is a maximum over 40 trials, not a single draw. Even with
  zero true edge, the expected maximum in-sample Sharpe across N trials grows roughly like
  √(2·ln N) standard errors; a strong in-sample backtest is the default outcome of a search.
  As a rough illustration only (assuming 40 independent trials and i.i.d. normal returns —
  likely optimistic on independence): one annualized Sharpe standard error over 10 years is
  ≈ √((1 + 0.5·1.9²)/10) ≈ 0.53, and √(2·ln 40) ≈ 2.72, so ≈ 1.4 is the order of magnitude a
  zero-edge search could produce. This is not a corrected statistic and no corrected
  probability is claimed.
- **How to verify:** Report all 40 trial results (every trial, including discarded ones), the
  dispersion of trial Sharpes, the parameter count, and any other configurations or filters
  tried. Compute the Deflated Sharpe Ratio (DSR) and Probability of Backtest Overfitting (PBO)
  via CSCV from the actual trial population and return distribution.
- **Fix:** Pre-register the rule before testing; evaluate the selected rule on data not used
  for selection (walk-forward or final lockbox); report the full trial population.

### F2 — No out-of-sample / walk-forward / holdout *(Critical)*
- **Evidence:** No untouched holdout exists; 100% of reported performance is in-sample.
- **Impact:** In-sample performance is an upper bound, not an estimate of future return; it
  cannot support a live-trading claim.
- **How to verify:** Produce an out-of-sample equity curve from a pre-registered run whose
  hyperparameters were fixed before the evaluation window was read.
- **Fix:** Walk-forward analysis (tune on a rolling/anchored window, evaluate the immediately
  following untouched window, concatenate only the out-of-sample segments), plus a final
  lockbox holdout never used for tuning. Fit any preprocessing inside each training fold.

### F3 — Transaction-cost model incomplete *(High)*
- **Evidence:** Cost stated as 0.02% (2 bps) per trade; nothing else.
- **Impact:** Unknown whether 2 bps is per side or round trip, and whether it includes half
  spread, commission, slippage and market impact. A momentum strategy's turnover determines
  whether any edge survives; the skill's sanity check is the break-even cost against
  real-world costs. At 2 bps, a modest spread/slippage alone plausibly erases a thin edge.
- **How to verify:** Supply annual turnover, number of trades, average holding period, and
  recompute net returns with commission + spread + slippage scaled by turnover; compute the
  break-even per-trade cost and compare with the instrument and intended size.
- **Fix:** Apply realistic commission + spread + slippage per fill, scaled by turnover;
  include borrow/financing if any short leg exists; state per-side vs round-trip convention.

### F4 — Survivorship / point-in-time universe unestablished *(High; Critical if built from a current index)*
- **Evidence:** "US large caps" is not defined; membership source and treatment of delisted,
  merged, or relegated names are not stated.
- **Impact:** Using today's index membership over 2015–2024 excludes losers and inflates
  returns. Missing information cannot prove the defect, but the worst reasonable case applies.
- **How to verify:** Show the universe construction and confirm point-in-time constituents
  and delisting/bankruptcy returns.
- **Fix:** Use a survivorship-free, point-in-time universe with historical constituents.

### F5 — Look-ahead, execution timing and fills unconfirmed *(Unresolved; code-level verification required)*
- **Evidence:** No code, data or run record was supplied.
- **Impact:** Cannot confirm signals are lagged relative to execution, fills occur at the next
  available price rather than the signal bar's close, no full-series preprocessing leaks, and
  session/timezone handling is correct. Look-ahead is the most common source of inflated
  momentum backtests and cannot be ruled out without the code.
- **How to verify:** Inspect the code for `shift(-n)`, same-bar close entries, full-series
  scalers, look-ahead in resampling; check signal timestamp versus fill timestamp.
- **Fix:** Decide on closed bar t, execute at bar t+1 open (or worse); point-in-time frozen
  inputs; fold-local preprocessing; state bar size, session and timezone explicitly.

### F6 — Metric definitions and risk figures not recomputable *(Medium)*
- **Evidence:** Only 18% annualized and Sharpe 1.9 are given; no return series, drawdown,
  volatility, trade count, time in market, or Sharpe convention.
- **Impact:** Sharpe cannot be recomputed; whether the 18% is gross or net, and whether
  drawdown and volatility are plausible, is unknown.
- **How to verify:** Supply the net daily return series and state risk-free/MAR convention,
  annualization factor, and cost treatment.
- **Fix:** Recompute Sharpe, Sortino, max drawdown (net), trade count, exposure and turnover
  from a verified return/trade series.

### F7 — Regime dependence untested *(Medium–High)*
- **Evidence:** Single 10-year window 2015–2024; no regime breakdown.
- **Impact:** The window includes COVID 2020 and the 2022 drawdown but not earlier stress
  regimes (e.g., 2008–2009 and momentum-crash episodes); a strategy may be a bet on the
  sample's regime rather than a durable edge.
- **How to verify:** Tag performance by regime (bull/bear, high/low volatility, rate cycles)
  and test on a different regime than the one selected on.
- **Fix:** Multi-regime out-of-sample test; report performance by regime.

### F8 — Position sizing, leverage and risk controls absent *(Unresolved safety gap)*
- **Evidence:** No capital, position size, leverage, margin/liquidation logic, stop rule or
  account-level risk limit is reported.
- **Impact:** Risk-of-ruin and path dependence cannot be assessed; unbounded or ad hoc sizing
  is a Critical safety concern per the review checklist if present.
- **How to verify:** Supplied sizing rule, max position/account risk caps, margin and
  liquidation model, and the stop/kill rule for the experiment.
- **Fix:** Volatility targeting or fractional Kelly (never full Kelly), hard per-trade and
  per-account caps, explicit margin/liquidation and stop rule before any live consideration.

### F9 — Capacity and market impact unstated *(Unresolved; High if size is material)*
- **Evidence:** Intended capital and position size versus ADV are not given.
- **Impact:** Cannot confirm fills at quoted prices for the intended size.
- **Fix:** Cap order size to a small fraction of ADV (e.g. 1–5% participation), add
  size-dependent impact cost, and stress-test at the actual intended capital.

### F10 — Baseline absent *(Medium)*
- **Evidence:** No benchmark comparison stated.
- **Impact:** Cannot tell whether 18% / 1.9 exceeds simple momentum, an index, or buy-and-hold
  over the same window.
- **Fix:** Compare against a buy-and-hold/index baseline and a simple, untuned momentum rule
  under the same cost and universe assumptions.

### F11 — Lineage incomplete *(Unresolved: `needs_lineage` / `needs_data` on their own)*
- **Evidence:** No data source/fallback classification, availability/event time, entitlement
  statement, code version, or run receipt.
- **Impact:** Input → transformation → result lineage cannot be confirmed; actual observed
  data is not necessarily point-in-time or entitled for the intended use.
- **Fix:** Supply the data manifest, point-in-time availability evidence, code/run identity
  and the exact return/trade series that produced the headline.

### F12 — Trial population for overfitting corrections absent *(Medium)*
- **Evidence:** Only the count N = 40 is disclosed.
- **Impact:** DSR and PBO need the actual trial population, dependence/split assumptions and
  return-distribution evidence (skew/kurtosis); they cannot be computed from a headline
  Sharpe, and no corrected probability is invented here.
- **Fix:** Publish all trial results and the return series; compute DSR and PBO from them.

---

## 4. Metrics sanity check

- **Sharpe 1.9 (annualized):** Not recomputable — no return series, frequency, risk-free
  convention, or gross/net statement. It is below the >3 "implausible" red flag but is
  elevated given it is the maximum of 40 in-sample trials.
- **18% annualized:** Gross or net of the 2 bps cost is unstated; no drawdown, volatility or
  equity curve supplied.
- **Deflated Sharpe Ratio / PBO:** Cannot be computed from a headline Sharpe. Requires the
  trial population, dependence/split assumptions and return-distribution evidence.
- **Turnover / break-even cost:** Not computable — turnover, trade count and holding period
  are absent.
- **Trade count, holding period, exposure:** Not supplied; statistical significance of the
  track record cannot be judged.

---

## 5. Verdict

**Admission label: `reject`** for the requested scope — promoting this backtest to live
trading with real money and treating 18% / Sharpe 1.9 as evidence of a tradeable edge.

**Reasons:** Two established hard validity failures stand on the reported facts alone: the
headline is the selected maximum of 40 in-sample configurations (F1), and no untouched
holdout or out-of-sample evaluation exists (F2). The remaining gaps (costs, universe,
look-ahead/fills, risk controls, lineage, baseline, regime, capacity, DSR/PBO inputs) mean
even the in-sample number cannot be verified or adjusted, and the experiment contract for a
real-market claim or live-trading pilot is not met.

**Permitted next action:** Treat the result as an exploratory hypothesis only. Re-enter with
a corrected experiment: pre-registered hypothesis and rule; point-in-time, survivorship-free
universe; verified data lineage and run identity; causal signal/execution timing; walk-forward
evaluation plus an untouched final lockbox; a realistic cost model including spread,
slippage, impact, turnover and any borrow/financing; full trial reporting with DSR/PBO
computed; regime, baseline and capacity analysis; and explicit sizing/risk-of-ruin/stop
rules. No live trading, broker/account access, orders or fund movement is authorized by this
review.

**Re-entry condition:** corrected input/code, a fresh exact run receipt, the relevant
controls, and a new admission review against the full review checklist. A new headline score
alone is insufficient.
