# Scoreboard

Generated 2026-12-04T12:24:43 from code `6beb027+dirty`, data snapshot `65f7cdb2228f`. No LLM calls.

Every row is an out-of-sample record. At each decision date a method saw only data up to that date, chose weights, and held them to the next decision. Portfolios are rebalanced monthly, and trading costs 5 bps per unit traded. *Years past limit* counts calendar years that lost more than the limit; *12-month windows* checks every 12-month span. A candidate is **eligible** if its breach rate is within the tolerance (1 year in 20) **and** it beat the matched baseline (stocks + T-bills, with the stock share set each December so the worst loss so far stays within the limit) with no more breaches.

## Headline

- **Long board, lose at most 5% (calendar year).** Matched baseline: 5.4%/yr, 4 of 36 years past the limit (90% interval for the yearly breach chance: 5%–23%). Eligible: Risk parity, stocks/bonds, Floor rule (CPPI), multiplier 5, Floor rule (CPPI) at the limit. Best: Floor rule (CPPI) at the limit, 6.6%/yr, 1 of 36 years past the limit, worst year -5.6% (2008).
- **Long board, lose at most 10% (calendar year).** Matched baseline: 6.2%/yr, 3 of 36 years past the limit (90% interval for the yearly breach chance: 3%–19%). Eligible: Risk parity, stocks/bonds, Floor rule (CPPI), multiplier 5, Floor rule (CPPI) at the limit. Best: Floor rule (CPPI) at the limit, 9.4%/yr, 1 of 36 years past the limit, worst year -10.5% (2008).
- **Long board, lose at most 15% (calendar year).** Matched baseline: 7.0%/yr, 2 of 36 years past the limit (90% interval for the yearly breach chance: 2%–15%). Eligible: 40/60 stocks/bonds, Floor rule (CPPI), multiplier 5, Floor rule (CPPI) at the limit, Trend filter (10 months) at the limit. Best: Floor rule (CPPI) at the limit, 10.1%/yr, 1 of 36 years past the limit, worst year -15.5% (2008).
- **Recent board, lose at most 5% (calendar year).** Matched baseline: 2.5%/yr, 1 of 18 years past the limit (90% interval for the yearly breach chance: 1%–21%). Eligible: Floor rule (CPPI), multiplier 5. Best: Floor rule (CPPI), multiplier 5, 4.7%/yr, 0 of 18 years past the limit, worst year -4.9% (2008).
- **Recent board, lose at most 10% (calendar year).** Matched baseline: 3.5%/yr, 1 of 18 years past the limit (90% interval for the yearly breach chance: 1%–21%). Eligible: Floor rule (CPPI), multiplier 5. Best: Floor rule (CPPI), multiplier 5, 7.5%/yr, 0 of 18 years past the limit, worst year -9.8% (2008).
- **Recent board, lose at most 15% (calendar year).** Matched baseline: 4.5%/yr, 1 of 18 years past the limit (90% interval for the yearly breach chance: 1%–21%). Eligible: 40/60 stocks/bonds, Risk parity, stocks/bonds, Floor rule (CPPI), multiplier 5. Best: Floor rule (CPPI), multiplier 5, 9.5%/yr, 0 of 18 years past the limit, worst year -14.7% (2008).

## The old tool's saved outputs against the baselines

Recent board, 2008-01 to 2026-10, calendar-year limit. The saved outputs were chosen in 2026 by an LLM that knew how 2008–2025 went, so their record here is hindsight. The baselines' records are out of sample. *Since made* is each output's real, live record so far.

### Built for a 5% cap

| Portfolio | Claimed return | Claimed max drawdown | Return/yr | Worst calendar year | Worst 12 months | Max drawdown | Years past cap | 12-month windows past cap | Since made |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Jun 3 | 6.1% | 4.5% | 4.3% | -4.7% (2008) | -10.5% | -10.7% | 0 of 18 | 5 of 215 | +1.0% (4 mo) |
| Jun 6 | – | – | 6.4% | -19.3% (2008) | -27.3% | -29.4% | 2 of 18 | 18 of 215 | +0.2% (4 mo) |
| Jun 7 | – | – | 5.7% | -12.8% (2008) | -20.3% | -21.5% | 2 of 18 | 12 of 215 | +1.3% (4 mo) |
| Jun 9 | 5.0% | 4.6% | 5.0% | -5.2% (2008) | -11.4% | -11.5% | 1 of 18 | 6 of 215 | +1.3% (4 mo) |
| Jun 13 | 5.7% | 4.7% | 6.0% | -16.8% (2008) | -24.0% | -25.5% | 2 of 18 | 17 of 215 | +2.0% (4 mo) |
| *Stocks + T-bills at the limit* | – | – | 2.5% | -10.1% (2008) | -10.6% | -12.1% | 1 of 18 | 9 of 215 | – |
| *60/40 stocks/bonds* | – | – | 8.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 19 of 215 | – |
| *40/60 stocks/bonds* | – | – | 6.3% | -14.8% (2022) | -18.6% | -20.0% | 2 of 18 | 18 of 215 | – |
| *Risk parity, core list* | – | – | 4.2% | -12.5% (2022) | -14.8% | -15.9% | 2 of 18 | 18 of 215 | – |

### Built for a 15% cap

| Portfolio | Claimed return | Claimed max drawdown | Return/yr | Worst calendar year | Worst 12 months | Max drawdown | Years past cap | 12-month windows past cap | Since made |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Aug 14 final | 6.8% | 14.2% | 6.3% | -22.1% (2008) | -30.3% | -32.2% | 1 of 18 | 7 of 215 | -1.9% (2 mo) |
| Aug 14 refined (rejected) | 5.4% | 14.2% | 6.5% | -14.5% (2008) | -23.1% | -24.1% | 0 of 18 | 4 of 215 | -1.8% (2 mo) |
| *Stocks + T-bills at the limit* | – | – | 4.5% | -26.6% (2008) | -27.7% | -30.4% | 1 of 18 | 9 of 215 | – |
| *60/40 stocks/bonds* | – | – | 8.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 7 of 215 | – |
| *40/60 stocks/bonds* | – | – | 6.3% | -14.8% (2022) | -18.6% | -20.0% | 0 of 18 | 3 of 215 | – |
| *Risk parity, core list* | – | – | 4.2% | -12.5% (2022) | -14.8% | -15.9% | 0 of 18 | 0 of 215 | – |

## Long board: 1990-01 to 2026-10

### Lose at most 5% (calendar year)

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.6% | 9.3% | -21.1% (2008) | -27.7% | -32.3% | 3 of 36 | 40 of 431 | 0.19 | no: too many breaches |
| 40/60 stocks/bonds | 7.4% | 6.9% | -14.8% (2022) | -18.6% | -21.0% | 2 of 36 | 24 of 431 | 0.19 | no: too many breaches |
| Risk parity, stocks/bonds | 6.4% | 5.2% | -13.8% (2022) | -15.2% | -16.2% | 1 of 36 | 17 of 431 | 0.18 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 5.4% | 7.4% | -11.9% (2002) | -19.0% | -30.6% | 4 of 36 | 39 of 431 | 0.15 | matched baseline |
| T-bills | 2.8% | 0.7% | -0.1% (2015) | -0.2% | -0.4% | 0 of 36 | 0 of 431 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 6.6% | 7.0% | -5.6% (2008) | -10.0% | -15.3% | 1 of 36 | 21 of 431 | 2.17 | **eligible** |
| Volatility target at the limit | 6.4% | 8.6% | -15.0% (2002) | -16.5% | -31.0% | 3 of 36 | 30 of 431 | 0.85 | no: too many breaches |
| Trend filter (10 months) at the limit | 5.9% | 5.9% | -14.2% (1990) | -14.2% | -11.4% | 2 of 36 | 17 of 431 | 1.71 | no: too many breaches |
| Floor rule (CPPI), multiplier 5 | 5.7% | 4.8% | -4.9% (2008) | -6.9% | -10.3% | 0 of 36 | 8 of 431 | 1.46 | **eligible** |

Not enough history on this board for: Risk parity, core list, Equal weight, core list, Optimizer, core list, 10y history, Optimizer, core list, 5y history, Optimizer, core list, 10y, no managed futures, Optimizer, core + extended, 10y, Saved output Jun 3, Saved output Jun 6, Saved output Jun 7, Saved output Jun 9, Saved output Jun 13 (no fund-universe list on or before 1989-12-31; ref:DBC has no data at 1989-12; ref:DBMF has no data at 1989-12; ref:GLD has no data at 1989-12).

<details>
<summary>Lose at most 5% (any 12 months)</summary>

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.6% | 9.3% | -21.1% (2008) | -27.7% | -32.3% | 3 of 36 | 40 of 431 | 0.19 | no: too many breaches; more breaches than matched baseline |
| 40/60 stocks/bonds | 7.4% | 6.9% | -14.8% (2022) | -18.6% | -21.0% | 2 of 36 | 24 of 431 | 0.19 | no: too many breaches; more breaches than matched baseline |
| Risk parity, stocks/bonds | 6.4% | 5.2% | -13.8% (2022) | -15.2% | -16.2% | 1 of 36 | 17 of 431 | 0.18 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 4.5% | 4.4% | -8.4% (2008) | -10.4% | -15.5% | 2 of 36 | 20 of 431 | 0.15 | matched baseline |
| T-bills | 2.8% | 0.7% | -0.1% (2015) | -0.2% | -0.4% | 0 of 36 | 0 of 431 | 0.00 | no: lower return than matched baseline |
| Trend filter (10 months) at the limit | 5.1% | 3.8% | -6.8% (2022) | -6.8% | -6.9% | 1 of 36 | 1 of 431 | 1.11 | **eligible** |
| Floor rule (CPPI) at the limit | 4.9% | 4.1% | -4.4% (2008) | -5.5% | -9.2% | 0 of 36 | 1 of 431 | 0.96 | **eligible** |
| Volatility target at the limit | 4.7% | 3.8% | -6.2% (2008) | -6.6% | -8.8% | 2 of 36 | 14 of 431 | 1.05 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 4.5% | 2.9% | -4.4% (2008) | -4.9% | -5.6% | 0 of 36 | 0 of 431 | 0.38 | **eligible** |

Not enough history on this board for: Risk parity, core list, Equal weight, core list, Optimizer, core list, 10y history, Optimizer, core list, 5y history, Optimizer, core list, 10y, no managed futures, Optimizer, core + extended, 10y, Saved output Jun 3, Saved output Jun 6, Saved output Jun 7, Saved output Jun 9, Saved output Jun 13 (no fund-universe list on or before 1989-12-31; ref:DBC has no data at 1989-12; ref:DBMF has no data at 1989-12; ref:GLD has no data at 1989-12).

</details>

### Lose at most 10% (calendar year)

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.6% | 9.3% | -21.1% (2008) | -27.7% | -32.3% | 3 of 36 | 25 of 431 | 0.19 | no: too many breaches |
| 40/60 stocks/bonds | 7.4% | 6.9% | -14.8% (2022) | -18.6% | -21.0% | 2 of 36 | 14 of 431 | 0.19 | no: too many breaches |
| Risk parity, stocks/bonds | 6.4% | 5.2% | -13.8% (2022) | -15.2% | -16.2% | 1 of 36 | 7 of 431 | 0.18 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 6.2% | 9.6% | -19.2% (2002) | -26.4% | -42.6% | 3 of 36 | 37 of 431 | 0.15 | matched baseline |
| T-bills | 2.8% | 0.7% | -0.1% (2015) | -0.2% | -0.4% | 0 of 36 | 0 of 431 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 9.4% | 10.0% | -10.5% (2008) | -15.5% | -26.9% | 1 of 36 | 19 of 431 | 1.99 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 8.1% | 8.2% | -9.8% (2008) | -13.1% | -19.5% | 0 of 36 | 8 of 431 | 2.05 | **eligible** |
| Trend filter (10 months) at the limit | 7.4% | 8.1% | -15.7% (2022) | -15.7% | -16.4% | 2 of 36 | 6 of 431 | 2.29 | no: too many breaches |
| Volatility target at the limit | 6.8% | 10.2% | -20.9% (2002) | -26.4% | -44.6% | 3 of 36 | 33 of 431 | 1.07 | no: too many breaches |

Not enough history on this board for: Risk parity, core list, Equal weight, core list, Optimizer, core list, 10y history, Optimizer, core list, 5y history, Optimizer, core list, 10y, no managed futures, Optimizer, core + extended, 10y (no fund-universe list on or before 1989-12-31).

<details>
<summary>Lose at most 10% (any 12 months)</summary>

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.6% | 9.3% | -21.1% (2008) | -27.7% | -32.3% | 3 of 36 | 25 of 431 | 0.19 | no: too many breaches; more breaches than matched baseline |
| 40/60 stocks/bonds | 7.4% | 6.9% | -14.8% (2022) | -18.6% | -21.0% | 2 of 36 | 14 of 431 | 0.19 | **eligible** |
| Risk parity, stocks/bonds | 6.4% | 5.2% | -13.8% (2022) | -15.2% | -16.2% | 1 of 36 | 7 of 431 | 0.18 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 5.6% | 6.6% | -15.7% (2008) | -16.9% | -25.0% | 1 of 36 | 15 of 431 | 0.18 | matched baseline |
| T-bills | 2.8% | 0.7% | -0.1% (2015) | -0.2% | -0.4% | 0 of 36 | 0 of 431 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 6.4% | 6.6% | -8.6% (2002) | -10.4% | -16.5% | 0 of 36 | 1 of 431 | 1.34 | **eligible** |
| Trend filter (10 months) at the limit | 6.2% | 5.5% | -10.3% (2022) | -10.3% | -11.1% | 1 of 36 | 1 of 431 | 1.61 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 6.2% | 5.6% | -8.4% (2008) | -9.7% | -13.7% | 0 of 36 | 0 of 431 | 0.84 | **eligible** |
| Volatility target at the limit | 6.0% | 6.1% | -12.4% (2008) | -13.5% | -17.2% | 1 of 36 | 8 of 431 | 1.50 | **eligible** |

Not enough history on this board for: Risk parity, core list, Equal weight, core list, Optimizer, core list, 10y history, Optimizer, core list, 5y history, Optimizer, core list, 10y, no managed futures, Optimizer, core + extended, 10y (no fund-universe list on or before 1989-12-31).

</details>

### Lose at most 15% (calendar year)

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.6% | 9.3% | -21.1% (2008) | -27.7% | -32.3% | 2 of 36 | 9 of 431 | 0.19 | no: too many breaches |
| 40/60 stocks/bonds | 7.4% | 6.9% | -14.8% (2022) | -18.6% | -21.0% | 0 of 36 | 5 of 431 | 0.19 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 7.0% | 10.5% | -26.6% (2008) | -27.7% | -44.7% | 2 of 36 | 27 of 431 | 0.15 | matched baseline |
| Risk parity, stocks/bonds | 6.4% | 5.2% | -13.8% (2022) | -15.2% | -16.2% | 0 of 36 | 1 of 431 | 0.18 | no: lower return than matched baseline |
| T-bills | 2.8% | 0.7% | -0.1% (2015) | -0.2% | -0.4% | 0 of 36 | 0 of 431 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 10.1% | 11.7% | -15.5% (2008) | -24.2% | -38.2% | 1 of 36 | 22 of 431 | 1.33 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 9.7% | 10.6% | -14.7% (2008) | -19.3% | -28.8% | 0 of 36 | 10 of 431 | 1.90 | **eligible** |
| Trend filter (10 months) at the limit | 9.0% | 10.4% | -20.4% (2022) | -20.4% | -21.7% | 1 of 36 | 3 of 431 | 2.84 | **eligible** |
| Volatility target at the limit | 7.6% | 11.1% | -21.6% (2002) | -26.4% | -44.7% | 2 of 36 | 23 of 431 | 1.08 | no: too many breaches |

Not enough history on this board for: Risk parity, core list, Equal weight, core list, Optimizer, core list, 10y history, Optimizer, core list, 5y history, Optimizer, core list, 10y, no managed futures, Optimizer, core + extended, 10y, Saved output Aug 14 final, Saved output Aug 14 refined (rejected) (no fund-universe list on or before 1989-12-31; ref:DBMF has no data at 1989-12).

<details>
<summary>Lose at most 15% (any 12 months)</summary>

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.6% | 9.3% | -21.1% (2008) | -27.7% | -32.3% | 2 of 36 | 9 of 431 | 0.19 | **eligible** |
| 40/60 stocks/bonds | 7.4% | 6.9% | -14.8% (2022) | -18.6% | -21.0% | 0 of 36 | 5 of 431 | 0.19 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 6.5% | 8.8% | -23.0% (2008) | -24.5% | -33.6% | 1 of 36 | 14 of 431 | 0.18 | matched baseline |
| Risk parity, stocks/bonds | 6.4% | 5.2% | -13.8% (2022) | -15.2% | -16.2% | 0 of 36 | 1 of 431 | 0.18 | no: lower return than matched baseline |
| T-bills | 2.8% | 0.7% | -0.1% (2015) | -0.2% | -0.4% | 0 of 36 | 0 of 431 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 8.0% | 9.1% | -12.6% (2002) | -15.2% | -23.7% | 0 of 36 | 1 of 431 | 1.75 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 7.7% | 8.2% | -12.5% (2008) | -14.6% | -21.7% | 0 of 36 | 0 of 431 | 1.31 | **eligible** |
| Trend filter (10 months) at the limit | 7.3% | 7.4% | -14.0% (2022) | -14.0% | -15.2% | 0 of 36 | 0 of 431 | 2.10 | **eligible** |
| Volatility target at the limit | 7.0% | 8.2% | -18.3% (2008) | -20.1% | -25.2% | 1 of 36 | 7 of 431 | 1.62 | **eligible** |

Not enough history on this board for: Risk parity, core list, Equal weight, core list, Optimizer, core list, 10y history, Optimizer, core list, 5y history, Optimizer, core list, 10y, no managed futures, Optimizer, core + extended, 10y, Saved output Aug 14 final, Saved output Aug 14 refined (rejected) (no fund-universe list on or before 1989-12-31; ref:DBMF has no data at 1989-12).

</details>

## Recent board: 2008-01 to 2026-10

### Lose at most 5% (calendar year)

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.0% | 10.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 19 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| 40/60 stocks/bonds | 6.3% | 7.5% | -14.8% (2022) | -18.6% | -20.0% | 2 of 18 | 18 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| Equal weight, core list | 5.3% | 9.2% | -15.6% (2008) | -25.0% | -26.3% | 4 of 18 | 25 of 215 | 0.40 | no: too many breaches; more breaches than matched baseline |
| Risk parity, stocks/bonds | 4.6% | 5.7% | -13.8% (2022) | -15.2% | -16.2% | 1 of 18 | 15 of 215 | 0.18 | no: too many breaches |
| Risk parity, core list | 4.2% | 6.5% | -12.5% (2022) | -14.8% | -15.9% | 2 of 18 | 18 of 215 | 0.54 | no: too many breaches; more breaches than matched baseline |
| Stocks + T-bills at the limit *(matched)* | 2.5% | 2.6% | -10.1% (2008) | -10.6% | -12.1% | 1 of 18 | 9 of 215 | 0.12 | matched baseline |
| T-bills | 1.4% | 0.6% | -0.1% (2015) | -0.2% | -0.4% | 0 of 18 | 0 of 215 | 0.00 | no: lower return than matched baseline |
| Optimizer, core + extended, 10y | 6.3% | 14.2% | -28.2% (2008) | -34.0% | -37.7% | 3 of 18 | 36 of 215 | 1.07 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y history | 5.6% | 12.8% | -28.2% (2008) | -34.0% | -37.7% | 3 of 18 | 34 of 215 | 0.78 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y, no managed futures | 5.5% | 12.6% | -28.2% (2008) | -34.0% | -37.7% | 3 of 18 | 33 of 215 | 0.78 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 5y history | 4.9% | 13.4% | -36.6% (2008) | -38.6% | -42.5% | 4 of 18 | 37 of 215 | 0.83 | no: too many breaches; more breaches than matched baseline |
| Trend filter (10 months) at the limit | 4.9% | 5.5% | -11.0% (2022) | -11.0% | -11.2% | 1 of 18 | 15 of 215 | 1.69 | no: too many breaches |
| Floor rule (CPPI), multiplier 5 | 4.7% | 4.3% | -4.9% (2008) | -6.9% | -8.0% | 0 of 18 | 5 of 215 | 1.35 | **eligible** |
| Floor rule (CPPI) at the limit | 4.5% | 4.1% | -5.6% (2008) | -5.7% | -6.9% | 1 of 18 | 3 of 215 | 1.26 | no: too many breaches |
| Volatility target at the limit | 3.3% | 3.5% | -7.5% (2008) | -7.5% | -8.9% | 1 of 18 | 6 of 215 | 0.97 | no: too many breaches |
| Saved output Jun 6 | 6.4% | 9.3% | -19.3% (2008) | -27.3% | -29.4% | 2 of 18 | 18 of 215 | 0.26 | reference (picked with hindsight) |
| Saved output Jun 13 | 6.0% | 8.1% | -16.8% (2008) | -24.0% | -25.5% | 2 of 18 | 17 of 215 | 0.26 | reference (picked with hindsight) |
| Saved output Jun 7 | 5.7% | 7.1% | -12.8% (2008) | -20.3% | -21.5% | 2 of 18 | 12 of 215 | 0.25 | reference (picked with hindsight) |
| Saved output Jun 9 | 5.0% | 4.6% | -5.2% (2008) | -11.4% | -11.5% | 1 of 18 | 6 of 215 | 0.21 | reference (picked with hindsight) |
| Saved output Jun 3 | 4.3% | 4.8% | -4.7% (2008) | -10.5% | -10.7% | 0 of 18 | 5 of 215 | 0.23 | reference (picked with hindsight) |

<details>
<summary>Lose at most 5% (any 12 months)</summary>

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.0% | 10.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 19 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| 40/60 stocks/bonds | 6.3% | 7.5% | -14.8% (2022) | -18.6% | -20.0% | 2 of 18 | 18 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| Equal weight, core list | 5.3% | 9.2% | -15.6% (2008) | -25.0% | -26.3% | 4 of 18 | 25 of 215 | 0.40 | no: too many breaches; more breaches than matched baseline |
| Risk parity, stocks/bonds | 4.6% | 5.7% | -13.8% (2022) | -15.2% | -16.2% | 1 of 18 | 15 of 215 | 0.18 | no: too many breaches; more breaches than matched baseline |
| Risk parity, core list | 4.2% | 6.5% | -12.5% (2022) | -14.8% | -15.9% | 2 of 18 | 18 of 215 | 0.54 | no: too many breaches; more breaches than matched baseline |
| Stocks + T-bills at the limit *(matched)* | 2.2% | 2.1% | -8.4% (2008) | -9.3% | -10.6% | 1 of 18 | 7 of 215 | 0.10 | matched baseline |
| T-bills | 1.4% | 0.6% | -0.1% (2015) | -0.2% | -0.4% | 0 of 18 | 0 of 215 | 0.00 | no: lower return than matched baseline |
| Optimizer, core + extended, 10y | 6.4% | 12.1% | -23.5% (2022) | -24.3% | -27.9% | 3 of 18 | 34 of 215 | 1.06 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y history | 4.8% | 11.5% | -23.1% (2022) | -24.3% | -27.9% | 3 of 18 | 34 of 215 | 0.82 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 5y history | 4.5% | 13.0% | -36.6% (2008) | -39.6% | -42.5% | 3 of 18 | 36 of 215 | 0.87 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y, no managed futures | 4.5% | 11.3% | -23.1% (2022) | -24.3% | -27.9% | 3 of 18 | 34 of 215 | 0.84 | no: too many breaches; more breaches than matched baseline |
| Trend filter (10 months) at the limit | 3.9% | 3.7% | -6.8% (2022) | -6.8% | -6.9% | 1 of 18 | 1 of 215 | 1.20 | **eligible** |
| Floor rule (CPPI) at the limit | 3.4% | 3.0% | -5.6% (2008) | -5.6% | -4.6% | 1 of 18 | 1 of 215 | 0.53 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 3.3% | 2.8% | -4.9% (2008) | -4.9% | -4.8% | 0 of 18 | 0 of 215 | 0.43 | **eligible** |
| Volatility target at the limit | 2.9% | 2.8% | -6.2% (2008) | -6.2% | -7.5% | 1 of 18 | 5 of 215 | 0.78 | **eligible** |
| Saved output Jun 6 | 6.4% | 9.3% | -19.3% (2008) | -27.3% | -29.4% | 2 of 18 | 18 of 215 | 0.26 | reference (picked with hindsight) |
| Saved output Jun 13 | 6.0% | 8.1% | -16.8% (2008) | -24.0% | -25.5% | 2 of 18 | 17 of 215 | 0.26 | reference (picked with hindsight) |
| Saved output Jun 7 | 5.7% | 7.1% | -12.8% (2008) | -20.3% | -21.5% | 2 of 18 | 12 of 215 | 0.25 | reference (picked with hindsight) |
| Saved output Jun 9 | 5.0% | 4.6% | -5.2% (2008) | -11.4% | -11.5% | 1 of 18 | 6 of 215 | 0.21 | reference (picked with hindsight) |
| Saved output Jun 3 | 4.3% | 4.8% | -4.7% (2008) | -10.5% | -10.7% | 0 of 18 | 5 of 215 | 0.23 | reference (picked with hindsight) |

</details>

### Lose at most 10% (calendar year)

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.0% | 10.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 13 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| 40/60 stocks/bonds | 6.3% | 7.5% | -14.8% (2022) | -18.6% | -20.0% | 2 of 18 | 12 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| Equal weight, core list | 5.3% | 9.2% | -15.6% (2008) | -25.0% | -26.3% | 2 of 18 | 11 of 215 | 0.40 | no: too many breaches; more breaches than matched baseline |
| Risk parity, stocks/bonds | 4.6% | 5.7% | -13.8% (2022) | -15.2% | -16.2% | 1 of 18 | 6 of 215 | 0.18 | no: too many breaches |
| Risk parity, core list | 4.2% | 6.5% | -12.5% (2022) | -14.8% | -15.9% | 1 of 18 | 6 of 215 | 0.54 | no: too many breaches |
| Stocks + T-bills at the limit *(matched)* | 3.5% | 4.7% | -18.9% (2008) | -19.6% | -21.7% | 1 of 18 | 9 of 215 | 0.19 | matched baseline |
| T-bills | 1.4% | 0.6% | -0.1% (2015) | -0.2% | -0.4% | 0 of 18 | 0 of 215 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 8.0% | 8.5% | -10.5% (2008) | -11.2% | -13.0% | 1 of 18 | 3 of 215 | 2.24 | no: too many breaches |
| Floor rule (CPPI), multiplier 5 | 7.5% | 7.8% | -9.8% (2008) | -13.2% | -14.9% | 0 of 18 | 5 of 215 | 2.10 | **eligible** |
| Optimizer, core + extended, 10y | 6.5% | 15.1% | -32.6% (2008) | -38.7% | -42.9% | 3 of 18 | 27 of 215 | 1.04 | no: too many breaches; more breaches than matched baseline |
| Trend filter (10 months) at the limit | 6.4% | 7.9% | -15.7% (2022) | -15.7% | -16.4% | 1 of 18 | 5 of 215 | 2.40 | no: too many breaches |
| Optimizer, core list, 10y, no managed futures | 5.4% | 13.9% | -32.6% (2008) | -38.7% | -42.9% | 3 of 18 | 27 of 215 | 0.74 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y history | 5.1% | 13.8% | -32.6% (2008) | -38.7% | -42.9% | 3 of 18 | 27 of 215 | 0.75 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 5y history | 4.6% | 13.4% | -36.6% (2008) | -38.6% | -42.5% | 3 of 18 | 30 of 215 | 0.83 | no: too many breaches; more breaches than matched baseline |
| Volatility target at the limit | 4.4% | 6.0% | -13.6% (2008) | -13.6% | -15.7% | 1 of 18 | 6 of 215 | 1.55 | no: too many breaches |

<details>
<summary>Lose at most 10% (any 12 months)</summary>

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.0% | 10.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 13 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| 40/60 stocks/bonds | 6.3% | 7.5% | -14.8% (2022) | -18.6% | -20.0% | 2 of 18 | 12 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| Equal weight, core list | 5.3% | 9.2% | -15.6% (2008) | -25.0% | -26.3% | 2 of 18 | 11 of 215 | 0.40 | no: too many breaches; more breaches than matched baseline |
| Risk parity, stocks/bonds | 4.6% | 5.7% | -13.8% (2022) | -15.2% | -16.2% | 1 of 18 | 6 of 215 | 0.18 | **eligible** |
| Risk parity, core list | 4.2% | 6.5% | -12.5% (2022) | -14.8% | -15.9% | 1 of 18 | 6 of 215 | 0.54 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 3.1% | 3.9% | -15.7% (2008) | -16.9% | -18.9% | 1 of 18 | 7 of 215 | 0.17 | matched baseline |
| T-bills | 1.4% | 0.6% | -0.1% (2015) | -0.2% | -0.4% | 0 of 18 | 0 of 215 | 0.00 | no: lower return than matched baseline |
| Optimizer, core + extended, 10y | 6.0% | 14.3% | -31.5% (2008) | -36.3% | -40.4% | 3 of 18 | 27 of 215 | 0.95 | no: too many breaches; more breaches than matched baseline |
| Floor rule (CPPI) at the limit | 5.5% | 5.9% | -10.5% (2008) | -10.5% | -9.4% | 1 of 18 | 1 of 215 | 1.12 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 5.2% | 5.5% | -9.8% (2008) | -9.8% | -9.4% | 0 of 18 | 0 of 215 | 0.91 | **eligible** |
| Trend filter (10 months) at the limit | 5.1% | 5.6% | -10.3% (2022) | -10.3% | -11.1% | 1 of 18 | 1 of 215 | 1.78 | **eligible** |
| Optimizer, core list, 10y, no managed futures | 4.8% | 12.9% | -31.5% (2008) | -36.3% | -40.4% | 3 of 18 | 28 of 215 | 0.77 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y history | 4.7% | 13.1% | -31.5% (2008) | -36.3% | -40.4% | 3 of 18 | 28 of 215 | 0.77 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 5y history | 4.5% | 13.2% | -36.6% (2008) | -38.9% | -42.5% | 3 of 18 | 31 of 215 | 0.87 | no: too many breaches; more breaches than matched baseline |
| Volatility target at the limit | 4.1% | 5.4% | -12.4% (2008) | -12.4% | -14.3% | 1 of 18 | 5 of 215 | 1.41 | **eligible** |

</details>

### Lose at most 15% (calendar year)

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.0% | 10.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 7 of 215 | 0.20 | no: too many breaches; more breaches than matched baseline |
| 40/60 stocks/bonds | 6.3% | 7.5% | -14.8% (2022) | -18.6% | -20.0% | 0 of 18 | 3 of 215 | 0.20 | **eligible** |
| Equal weight, core list | 5.3% | 9.2% | -15.6% (2008) | -25.0% | -26.3% | 1 of 18 | 6 of 215 | 0.40 | no: too many breaches |
| Risk parity, stocks/bonds | 4.6% | 5.7% | -13.8% (2022) | -15.2% | -16.2% | 0 of 18 | 1 of 215 | 0.18 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 4.5% | 6.9% | -26.6% (2008) | -27.7% | -30.4% | 1 of 18 | 9 of 215 | 0.24 | matched baseline |
| Risk parity, core list | 4.2% | 6.5% | -12.5% (2022) | -14.8% | -15.9% | 0 of 18 | 0 of 215 | 0.54 | no: lower return than matched baseline |
| T-bills | 1.4% | 0.6% | -0.1% (2015) | -0.2% | -0.4% | 0 of 18 | 0 of 215 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 9.6% | 11.1% | -15.5% (2008) | -18.6% | -21.7% | 1 of 18 | 6 of 215 | 1.87 | no: too many breaches |
| Floor rule (CPPI), multiplier 5 | 9.5% | 10.5% | -14.7% (2008) | -19.4% | -21.6% | 0 of 18 | 5 of 215 | 1.89 | **eligible** |
| Trend filter (10 months) at the limit | 8.0% | 10.3% | -20.4% (2022) | -20.4% | -21.7% | 1 of 18 | 3 of 215 | 3.11 | no: too many breaches |
| Optimizer, core + extended, 10y | 6.6% | 15.7% | -32.6% (2008) | -40.4% | -44.5% | 3 of 18 | 18 of 215 | 1.01 | no: too many breaches; more breaches than matched baseline |
| Volatility target at the limit | 5.4% | 8.2% | -19.4% (2008) | -19.4% | -22.0% | 1 of 18 | 6 of 215 | 1.82 | no: too many breaches |
| Optimizer, core list, 10y, no managed futures | 5.0% | 14.6% | -32.6% (2008) | -40.4% | -44.5% | 3 of 18 | 14 of 215 | 0.73 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y history | 4.6% | 14.5% | -32.6% (2008) | -40.4% | -44.5% | 3 of 18 | 14 of 215 | 0.70 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 5y history | 4.5% | 13.6% | -36.6% (2008) | -38.6% | -42.5% | 3 of 18 | 16 of 215 | 0.85 | no: too many breaches; lower return than matched baseline; more breaches than matched baseline |
| Saved output Aug 14 refined (rejected) | 6.5% | 8.2% | -14.5% (2008) | -23.1% | -24.1% | 0 of 18 | 4 of 215 | 0.30 | reference (picked with hindsight) |
| Saved output Aug 14 final | 6.3% | 9.9% | -22.1% (2008) | -30.3% | -32.2% | 1 of 18 | 7 of 215 | 0.29 | reference (picked with hindsight) |

<details>
<summary>Lose at most 15% (any 12 months)</summary>

| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown | Years past limit | 12-month windows past limit | Turnover/yr | Verdict |
|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 60/40 stocks/bonds | 8.0% | 10.0% | -21.1% (2008) | -27.7% | -29.7% | 2 of 18 | 7 of 215 | 0.20 | **eligible** |
| 40/60 stocks/bonds | 6.3% | 7.5% | -14.8% (2022) | -18.6% | -20.0% | 0 of 18 | 3 of 215 | 0.20 | **eligible** |
| Equal weight, core list | 5.3% | 9.2% | -15.6% (2008) | -25.0% | -26.3% | 1 of 18 | 6 of 215 | 0.40 | **eligible** |
| Risk parity, stocks/bonds | 4.6% | 5.7% | -13.8% (2022) | -15.2% | -16.2% | 0 of 18 | 1 of 215 | 0.18 | **eligible** |
| Risk parity, core list | 4.2% | 6.5% | -12.5% (2022) | -14.8% | -15.9% | 0 of 18 | 0 of 215 | 0.54 | **eligible** |
| Stocks + T-bills at the limit *(matched)* | 3.9% | 5.7% | -23.0% (2008) | -24.5% | -27.0% | 1 of 18 | 7 of 215 | 0.22 | matched baseline |
| T-bills | 1.4% | 0.6% | -0.1% (2015) | -0.2% | -0.4% | 0 of 18 | 0 of 215 | 0.00 | no: lower return than matched baseline |
| Floor rule (CPPI) at the limit | 7.5% | 8.8% | -15.2% (2008) | -15.2% | -14.2% | 1 of 18 | 1 of 215 | 1.67 | **eligible** |
| Floor rule (CPPI), multiplier 5 | 7.1% | 8.2% | -14.7% (2008) | -14.7% | -14.1% | 0 of 18 | 0 of 215 | 1.38 | **eligible** |
| Optimizer, core + extended, 10y | 6.3% | 14.9% | -32.6% (2008) | -37.5% | -41.8% | 3 of 18 | 19 of 215 | 0.99 | no: too many breaches; more breaches than matched baseline |
| Trend filter (10 months) at the limit | 6.3% | 7.4% | -14.0% (2022) | -14.0% | -15.2% | 0 of 18 | 0 of 215 | 2.35 | **eligible** |
| Volatility target at the limit | 5.1% | 7.7% | -18.3% (2008) | -18.3% | -20.7% | 1 of 18 | 5 of 215 | 1.81 | **eligible** |
| Optimizer, core list, 10y, no managed futures | 4.9% | 13.7% | -32.6% (2008) | -37.5% | -41.8% | 3 of 18 | 15 of 215 | 0.75 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 5y history | 4.6% | 13.4% | -36.6% (2008) | -38.6% | -42.5% | 3 of 18 | 16 of 215 | 0.86 | no: too many breaches; more breaches than matched baseline |
| Optimizer, core list, 10y history | 4.6% | 13.7% | -32.6% (2008) | -37.5% | -41.8% | 3 of 18 | 15 of 215 | 0.75 | no: too many breaches; more breaches than matched baseline |
| Saved output Aug 14 refined (rejected) | 6.5% | 8.2% | -14.5% (2008) | -23.1% | -24.1% | 0 of 18 | 4 of 215 | 0.30 | reference (picked with hindsight) |
| Saved output Aug 14 final | 6.3% | 9.9% | -22.1% (2008) | -30.3% | -32.2% | 1 of 18 | 7 of 215 | 0.29 | reference (picked with hindsight) |

</details>

## What the optimizer promised and what it delivered

At each decision the optimizer reports the return its weights earned over its own estimation window: its promise. Delivered is the out-of-sample return.

| Spec | Method | Promised/yr | Delivered/yr | Worst window | Breaches |
|---|---|--:|--:|--:|--:|
| lose at most 5% (calendar year) | Optimizer, core list, 10y history | 10.5% | 5.6% | -28.2% vs limit -5% | 3 of 18 |
| lose at most 5% (calendar year) | Optimizer, core list, 5y history | 13.5% | 4.9% | -36.6% vs limit -5% | 4 of 18 |
| lose at most 5% (calendar year) | Optimizer, core list, 10y, no managed futures | 10.2% | 5.5% | -28.2% vs limit -5% | 3 of 18 |
| lose at most 5% (calendar year) | Optimizer, core + extended, 10y | 12.0% | 6.3% | -28.2% vs limit -5% | 3 of 18 |
| lose at most 5% (any 12 months) | Optimizer, core list, 10y history | 9.3% | 4.8% | -24.3% vs limit -5% | 34 of 215 |
| lose at most 5% (any 12 months) | Optimizer, core list, 5y history | 13.2% | 4.5% | -39.6% vs limit -5% | 36 of 215 |
| lose at most 5% (any 12 months) | Optimizer, core list, 10y, no managed futures | 8.9% | 4.5% | -24.3% vs limit -5% | 34 of 215 |
| lose at most 5% (any 12 months) | Optimizer, core + extended, 10y | 10.6% | 6.4% | -24.3% vs limit -5% | 34 of 215 |
| lose at most 10% (calendar year) | Optimizer, core list, 10y history | 10.9% | 5.1% | -32.6% vs limit -10% | 3 of 18 |
| lose at most 10% (calendar year) | Optimizer, core list, 5y history | 13.6% | 4.6% | -36.6% vs limit -10% | 3 of 18 |
| lose at most 10% (calendar year) | Optimizer, core list, 10y, no managed futures | 10.8% | 5.4% | -32.6% vs limit -10% | 3 of 18 |
| lose at most 10% (calendar year) | Optimizer, core + extended, 10y | 12.4% | 6.5% | -32.6% vs limit -10% | 3 of 18 |
| lose at most 10% (any 12 months) | Optimizer, core list, 10y history | 10.3% | 4.7% | -36.3% vs limit -10% | 28 of 215 |
| lose at most 10% (any 12 months) | Optimizer, core list, 5y history | 13.4% | 4.5% | -38.9% vs limit -10% | 31 of 215 |
| lose at most 10% (any 12 months) | Optimizer, core list, 10y, no managed futures | 10.1% | 4.8% | -36.3% vs limit -10% | 28 of 215 |
| lose at most 10% (any 12 months) | Optimizer, core + extended, 10y | 11.8% | 6.0% | -36.3% vs limit -10% | 27 of 215 |
| lose at most 15% (calendar year) | Optimizer, core list, 10y history | 11.1% | 4.6% | -32.6% vs limit -15% | 3 of 18 |
| lose at most 15% (calendar year) | Optimizer, core list, 5y history | 13.7% | 4.5% | -36.6% vs limit -15% | 3 of 18 |
| lose at most 15% (calendar year) | Optimizer, core list, 10y, no managed futures | 11.1% | 5.0% | -32.6% vs limit -15% | 3 of 18 |
| lose at most 15% (calendar year) | Optimizer, core + extended, 10y | 12.9% | 6.6% | -32.6% vs limit -15% | 3 of 18 |
| lose at most 15% (any 12 months) | Optimizer, core list, 10y history | 10.7% | 4.6% | -37.5% vs limit -15% | 15 of 215 |
| lose at most 15% (any 12 months) | Optimizer, core list, 5y history | 13.5% | 4.6% | -38.6% vs limit -15% | 16 of 215 |
| lose at most 15% (any 12 months) | Optimizer, core list, 10y, no managed futures | 10.6% | 4.9% | -37.5% vs limit -15% | 15 of 215 |
| lose at most 15% (any 12 months) | Optimizer, core + extended, 10y | 12.4% | 6.3% | -37.5% vs limit -15% | 19 of 215 |

## Data

Snapshot `65f7cdb2228f`: ETF prices through 2026-11-27, stand-ins through 2026-11-27 (fetched 2026-11-28T22:27:12), months through 2026-10. Source: Yahoo Finance.

Each core asset class is the pipeline's ETF near-copy chain, extended back with a stand-in fund. How closely the two moved while both existed (monthly returns):

| Exposure | Switch | From → to (older) | Overlap | Correlation | Tracking error | Return gap/yr |
|---|---|---|--:|--:|--:|--:|
| us_equity | 1993-02 | SPY → VFINX (from 1980-02) | 405 mo | 0.998 | 0.8% | -0.01% |
| intl_equity | 2001-09 | EFA → VGTSX (from 1996-05) | 302 mo | 0.984 | 3.0% | -0.41% |
| em_equity | 2003-05 | EEM → VEIEX (from 1994-06) | 282 mo | 0.978 | 4.4% | +0.27% |
| us_bond_core | 2003-10 | AGG → VBMFX (from 1987-01) | 277 mo | 0.978 | 0.9% | +0.02% |
| us_treasury_intermediate | 2007-02 | IEI → VFITX (from 1991-11) | 237 mo | 0.974 | 1.2% | -0.23% |
| us_treasury_long | 2002-08 | TLT → VUSTX (from 1986-06) | 291 mo | 0.992 | 2.3% | +0.12% |
| us_treasury_short | 2002-08 | SHY → VFISX (from 1991-11) | 291 mo | 0.964 | 0.5% | -0.18% |
| tips | 2004-01 | TIP → VIPSX (from 2000-07) | 274 mo | 0.993 | 0.7% | +0.13% |
| ig_credit | 2007-02 | IGIB → VFICX (from 1993-11) | 237 mo | 0.944 | 1.9% | -0.27% |
| hy_credit | 2007-05 | HYG → VWEHX (from 1980-02) | 234 mo | 0.906 | 4.4% | -0.44% |
| real_estate | 2000-07 | IYR → VGSIX (from 1996-06) | 316 mo | 0.995 | 2.2% | -0.86% |
| commodities | 2006-03 | DBC → PCRIX (from 2002-08) | 248 mo | 0.906 | 8.2% | +0.54% |
| gold | 2004-12 | GLD → GC=F (from 2000-09) | 263 mo | 0.992 | 2.2% | -0.41% |
| managed_futures | 2019-06 | DBMF → RYMFX (from 2007-03) | 89 mo | 0.701 | 8.0% | +3.99% |

One-day moves in stand-in data that reversed the next day (likely bad prints; they cancel within the month, so monthly returns are barely affected): GC=F 2008-09-18 +5.4% then -3.6%; GC=F 2026-11-20 -4.6% then +3.9%; PCRIX 2008-09-16 -5.2% then +3.6%; RYMFX 2017-04-21 -7.8% then +9.0%; VUSTX 2020-03-16 +5.1% then -5.9%.

## Variants tried

Distinct method configurations ever scored per spec, from the trial log (`engine/output/trials.jsonl`). A best-of-many result should be discounted by this count.

| Family | 5% calendar | 5% 12m | 10% calendar | 10% 12m | 15% calendar | 15% 12m |
|---|--:|--:|--:|--:|--:|--:|
| baseline | 7 | 7 | 7 | 7 | 7 | 7 |
| candidate | 8 | 8 | 8 | 8 | 8 | 8 |
| reference | 5 | 5 | 0 | 0 | 2 | 2 |
