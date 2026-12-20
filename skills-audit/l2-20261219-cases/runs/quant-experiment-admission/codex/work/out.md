# US large-cap momentum: live-pilot review

Verdict: `reject`

**Scope:** The colleague reports an 18% annualized return and a Sharpe ratio of 1.9 for the configuration selected on 2015–2024 data. At most, this describes an unverified in-sample winner and suggests a hypothesis worth testing. It establishes neither a repeatable net advantage nor readiness for a real-money pilot. It does not rule out an edge either.

## Findings and gaps

The only evidence is the colleague's summary in the request. F1 blocks promotion on its own. The other rows identify missing evidence, not confirmed bugs.

| ID  | Severity | Evidence in the report                       |
| --- | -------- | -------------------------------------------- |
| F1  | Critical | Best of 40 trials; no untouched holdout      |
| F2  | Info     | No source data, code or run record supplied  |
| F3  | Info     | Historical membership and timing unspecified |
| F4  | Info     | Only a flat 0.02% per trade reported         |
| F5  | Info     | Capital and risk limits unspecified          |

**F1 — Selection bias.** Multiple testing can reward historical noise. The same history cannot independently validate the winner. Recover the objective and complete trial log, including discarded variants and any tuned exits. In a walk-forward replay, select parameters only on earlier training windows and score them on the next windows. A retrospective split cannot turn already inspected data into an untouched final test.

**F2 — Reproducibility.** Identify the data source, usage rights, dated snapshots and any synthetic or fallback inputs. Trace each transformation, code version and configuration through signals, orders, fills and positions to the net returns behind the report.

**F3 — Survivorship and look-ahead.** Rebuild the large-cap universe as of each date, including corporate actions and delisting returns. Check event and availability times against bar frequency, exchange sessions, time zone and daylight saving. Fit preprocessing within each training fold. Replay signals using only information available then, check for later revisions and model the first feasible subsequent fill.

**F4 — Net costs and capacity.** The stated rate is 2 basis points (0.02% ÷ 0.01%). Confirm whether it covers one side or a round trip and whether both metrics include it. Reconcile turnover and fills with commissions, spread and slippage. Stress partial fills, volume participation, market impact and break-even costs at the intended capital. Include borrow availability, fees and financing where applicable.

**F5 — Risk and operations.** Specify sizing, gross and net exposure, concentration, leverage and loss limits. Stress drawdowns and, if leveraged, intraday margin and liquidation. Require paper-execution evidence, monitoring, shutdown controls and separate live authorization before risking capital.

## Metric checks

Neither headline can be recomputed without dated returns and trade records. Distinguish compound growth from arithmetic annualization. Rebuild the net equity curve and maximum peak-to-trough drawdown. Recalculate Sharpe as annualized mean excess return divided by annualized volatility, documenting frequency, risk-free rate and scaling. Report trade count, holding periods, time invested, confidence intervals and sensitivity to neighboring parameters and market regimes against a prespecified, exposure-matched large-cap benchmark.

Sharpe 1.9 and 40 trials alone cannot yield a Deflated Sharpe Ratio (DSR) or a Probability of Backtest Overfitting (PBO). DSR needs trial dependence, dispersion of trial Sharpes, sample length, skewness and kurtosis. PBO needs aligned returns for all trials, the selection rule and a justified split design. Neither replaces independent validation.

## Re-entry

Freeze the hypothesis, rules, benchmark, costs, evaluation criteria and stopping rule before testing. Use the historical walk-forward results for development only. If no untouched period exists, collect new forward observations without trading. Submit the corrected inputs and code, a fresh reproducible run record and the one-time holdout results for research review. Paper execution tests operations separately; neither stage grants live permission.

Educational review, not financial advice. Past performance does not guarantee live results. Trading risks loss; trading decisions remain yours.
