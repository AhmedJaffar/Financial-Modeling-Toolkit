# Changelog

## Unreleased

- Fix `minimum_variance` returning equal weights when variances are very small.
- Fix `bond_yield` failing with a division by zero on bonds with hundreds of coupons.
- Fix `audit()` reporting rounding as errors in models with very large amounts.
- Report no Sharpe ratio for constant returns instead of an enormous one.
- Reject indefinite covariance matrices at any scale.
- Vary currency amounts by 10% in default sensitivity axes, instead of by one cent.
- Explain what is missing when importing a workbook this toolkit did not create, and
  accept model names that start with "=".
- Handle dependency chains of any length in `circular_references`.

## 0.3.0

- Add OAS/EWMA covariance, convex risk budgeting, Black–Litterman, and sparse CVaR.
- Add OU estimation, Kalman hedge filtering, Gaussian GARCH, and Gaussian HMM.
- Add event-purged CV/embargo and probabilistic/deflated Sharpe diagnostics.
- Add randomized Sobol Asian valuation with independent-pilot control variates.
- Add inventory quote and optimal-liquidation research models.
- Add advanced synthetic lab, methodology/reference notes, and 37 tests.

## 0.2.0

- Add portfolio construction with target returns and allocation bounds.
- Add walk-forward research, covariance shrinkage, transaction-cost backtesting,
  drifted holdings, and lagged signals.
- Add performance, historical VaR/ES, volatility allocation, and linear stress P&L.
- Add factor regression with HC1/Newey–West standard errors.
- Add European options, Greeks, implied volatility, bullet bond yield/duration/convexity.
- Add year-specific operating forecasts, Excel driver round trips, credit covenant
  checks, valuation multiples, and seeded correlated DCF simulations.
- Add optional quant/all installation extras, methodology, synthetic research example,
  and 24 tests covering numerical benchmarks and research controls.

## 0.1.0

- Integrated condensed three-statement forecast, DCF, scenarios, sensitivity,
  model checks, Excel import/export, and automated tagged releases.
