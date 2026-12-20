# Does S&P 500 momentum predict returns?

**Research hypothesis only.** The reported association is small and positive. It does not establish out-of-sample predictability or profit after costs.

## Market facts

The S&P 500 tracks large-cap U.S. equities (S&P Dow Jones Indices). No market returns were supplied.

## Dataset facts

The supplied summary describes daily S&P 500 data for 2024–2026. It does not specify index versus constituent prices, exact dates, sample size, vendor, fallback data or price adjustments. Full-year 2026 coverage is unconfirmed.

## Derived features

Momentum uses past performance to predict subsequent returns. The scoring rule, lookback and signal timing are unspecified. Daily inputs do not imply a one-day forecast horizon.

## Model inference

The reported **mean information coefficient (IC) is 0.03**. IC measures correlation with subsequent returns, not portfolio performance. If **t = 1.8** tests zero mean IC, it falls short of significance at 5% in a two-sided test (NIST, *Student’s t* table). The correlation method, treatment of serial dependence and number of trials are unknown.

## Backtest results

Reported **annual turnover is 120%**. Whether it counts one or both sides of trades is unclear. Without portfolio weights, a return series or cost assumptions, net profit and drawdown remain unknown.

**Next step (`needs_lineage`).** The figures could not be independently reproduced from the summary. Obtain the data, code and run records. Check for look-ahead and survivorship bias, then test the fixed rule on untouched dates with realistic spreads, fees and slippage.

*Research only, not investment advice. Backtests do not guarantee live results.*
