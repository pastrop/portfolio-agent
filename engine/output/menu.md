# The menu: chance of breaking the limit, and what it buys

Generated 2026-12-04T12:26:45, data snapshot `65f7cdb2228f`, as of 2026-10. No LLM calls.

Each option was run over 20,000 made-up 36-month paths, each built from six 6-month stretches of real history (1987-01 to 2026-10) picked at random. Stocks, T-bills and bonds always come from the same months. The last 12 months of each path are the measured year. Trading costs 5 bp per unit traded.

- **Chance of a year past the limit**: share of the made-up years that lost more than the limit.
- **Typical return**: growth rate across all the made-up years.
- **Actual years past the limit**: the same rule run once over the real history, with each year's (or 12-month window's) loss counted. This is in-sample: the rules below are not fitted to it, but the made-up years are drawn from it. When the chance is well below the actual rate, the made-up years are missing the long slides (2000–02, 2008) that 6-month stretches break up.
- *(fitted)* marks the setting the scoreboard's "at the limit" method holds now (largest setting whose worst loss on all stock/T-bill history up to last December stayed within the limit).
- Monthly data: a fall inside a month is not seen until month-end, so the floor rule's chances are for monthly checks.

## Lose at most 5% (calendar year)

For each chance you accept of a year past the limit, the option with the highest typical return whose chance is at or below it. *Extra return per point* compares each row with the row above.

| Accepted chance | Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) | Extra return per point |
|--:|---|---|--:|--:|--:|--:|--:|--:|--:|
| up to 0.5% | Floor rule (CPPI) | multiplier 4.75 *(fitted)* | 0.3% | 0.0% | 5.8% | -2.6% | 0 of 38 | 6.0% | – |
| up to 1.0% | Floor rule (CPPI) | multiplier 5 | 0.6% | 0.0% | 6.0% | -2.9% | 0 of 38 | 6.1% | 0.38% |
| up to 3.0% | Floor rule (CPPI) | multiplier 6 | 2.6% | 0.1% | 6.5% | -3.6% | 1 of 38 | 6.7% | 0.26% |
| up to 5.0% | 40%/60% stocks/bonds | – | 4.5% | 1.8% | 7.7% | -4.3% | 2 of 38 | 7.8% | 0.64% |
| up to 7.5% | 60%/40% stocks/bonds | – | 7.2% | 3.7% | 8.9% | -7.7% | 3 of 38 | 9.1% | 0.45% |
| up to 10.0% | Stocks + T-bills | 75% stocks | 9.8% | 5.6% | 9.3% | -10.8% | 5 of 38 | 9.4% | 0.14% |

<details>
<summary>All options, 5% (calendar year)</summary>

| Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) |
|---|---|--:|--:|--:|--:|--:|--:|
| Stocks + T-bills | 5% stocks | 0.0% | 0.0% | 3.5% | 0.5% | 0 of 38 | 3.5% |
| Stocks + T-bills | 10% stocks | 0.0% | 0.0% | 4.0% | 0.3% | 0 of 38 | 3.9% |
| Stocks + T-bills | 14% stocks *(fitted)* | 0.3% | 0.0% | 4.3% | -0.1% | 0 of 38 | 4.3% |
| Stocks + T-bills | 15% stocks | 0.4% | 0.0% | 4.4% | -0.2% | 1 of 38 | 4.4% |
| Stocks + T-bills | 20% stocks | 1.1% | 0.1% | 4.8% | -1.0% | 1 of 38 | 4.8% |
| Stocks + T-bills | 25% stocks | 2.0% | 0.2% | 5.3% | -1.8% | 1 of 38 | 5.3% |
| Stocks + T-bills | 30% stocks | 2.8% | 0.6% | 5.7% | -2.6% | 2 of 38 | 5.7% |
| Stocks + T-bills | 35% stocks | 3.6% | 1.1% | 6.1% | -3.5% | 3 of 38 | 6.1% |
| Stocks + T-bills | 40% stocks | 4.4% | 1.7% | 6.5% | -4.4% | 3 of 38 | 6.6% |
| Stocks + T-bills | 45% stocks | 5.3% | 2.3% | 6.9% | -5.3% | 3 of 38 | 7.0% |
| Stocks + T-bills | 50% stocks | 6.1% | 2.8% | 7.3% | -6.2% | 3 of 38 | 7.4% |
| Stocks + T-bills | 55% stocks | 6.9% | 3.3% | 7.7% | -7.1% | 3 of 38 | 7.8% |
| Stocks + T-bills | 60% stocks | 7.7% | 3.9% | 8.1% | -8.0% | 4 of 38 | 8.2% |
| Stocks + T-bills | 65% stocks | 8.5% | 4.4% | 8.5% | -8.9% | 4 of 38 | 8.6% |
| Stocks + T-bills | 70% stocks | 9.2% | 5.0% | 8.9% | -9.9% | 4 of 38 | 9.0% |
| Stocks + T-bills | 75% stocks | 9.8% | 5.6% | 9.3% | -10.8% | 5 of 38 | 9.4% |
| Stocks + T-bills | 80% stocks | 10.6% | 6.1% | 9.7% | -11.8% | 5 of 38 | 9.8% |
| Stocks + T-bills | 85% stocks | 11.2% | 6.6% | 10.0% | -12.8% | 5 of 38 | 10.2% |
| Stocks + T-bills | 90% stocks | 11.7% | 7.2% | 10.4% | -13.7% | 5 of 38 | 10.6% |
| Stocks + T-bills | 95% stocks | 12.3% | 7.8% | 10.7% | -14.6% | 5 of 38 | 11.0% |
| Stocks + T-bills | 100% stocks | 12.8% | 8.2% | 11.1% | -15.6% | 5 of 38 | 11.4% |
| Floor rule (CPPI) | multiplier 1 | 0.0% | 0.0% | 3.7% | 0.5% | 0 of 38 | 3.6% |
| Floor rule (CPPI) | multiplier 2 | 0.0% | 0.0% | 4.2% | -0.0% | 0 of 38 | 4.2% |
| Floor rule (CPPI) | multiplier 3 | 0.0% | 0.0% | 4.8% | -0.9% | 0 of 38 | 4.9% |
| Floor rule (CPPI) | multiplier 4 | 0.0% | 0.0% | 5.4% | -1.9% | 0 of 38 | 5.5% |
| Floor rule (CPPI) | multiplier 4.75 *(fitted)* | 0.3% | 0.0% | 5.8% | -2.6% | 0 of 38 | 6.0% |
| Floor rule (CPPI) | multiplier 5 | 0.6% | 0.0% | 6.0% | -2.9% | 0 of 38 | 6.1% |
| Floor rule (CPPI) | multiplier 6 | 2.6% | 0.1% | 6.5% | -3.6% | 1 of 38 | 6.7% |
| Floor rule (CPPI) | multiplier 8 | 4.4% | 0.9% | 7.3% | -4.9% | 1 of 38 | 7.6% |
| Floor rule (CPPI) | multiplier 10 | 7.5% | 1.4% | 7.8% | -5.6% | 3 of 38 | 8.5% |
| Floor rule (CPPI) | multiplier 12 | 9.5% | 1.8% | 8.2% | -6.1% | 4 of 38 | 9.1% |
| Floor rule (CPPI) | multiplier 15 | 15.7% | 2.4% | 8.5% | -7.3% | 6 of 38 | 9.5% |
| 40%/60% stocks/bonds | – | 4.5% | 1.8% | 7.7% | -4.3% | 2 of 38 | 7.8% |
| 60%/40% stocks/bonds | – | 7.2% | 3.7% | 8.9% | -7.7% | 3 of 38 | 9.1% |
| Trend filter (10 months) | 10% stocks | 0.0% | 0.0% | 3.7% | 0.3% | 0 of 38 | 3.7% |
| Trend filter (10 months) | 20% stocks | 0.0% | 0.0% | 4.4% | -0.5% | 0 of 38 | 4.4% |
| Trend filter (10 months) | 28% stocks *(fitted)* | 0.3% | 0.0% | 4.9% | -1.4% | 0 of 38 | 5.0% |
| Trend filter (10 months) | 30% stocks | 0.4% | 0.0% | 5.0% | -1.6% | 1 of 38 | 5.1% |
| Trend filter (10 months) | 40% stocks | 1.7% | 0.1% | 5.6% | -2.9% | 1 of 38 | 5.8% |
| Trend filter (10 months) | 50% stocks | 3.7% | 0.4% | 6.2% | -4.2% | 1 of 38 | 6.4% |
| Trend filter (10 months) | 60% stocks | 6.0% | 1.0% | 6.8% | -5.5% | 2 of 38 | 7.1% |
| Trend filter (10 months) | 70% stocks | 8.3% | 2.1% | 7.3% | -6.9% | 2 of 38 | 7.7% |
| Trend filter (10 months) | 80% stocks | 10.9% | 3.3% | 7.9% | -8.3% | 2 of 38 | 8.4% |
| Trend filter (10 months) | 90% stocks | 13.0% | 4.7% | 8.4% | -9.7% | 3 of 38 | 9.0% |
| Trend filter (10 months) | 100% stocks | 14.8% | 6.3% | 9.0% | -11.2% | 3 of 38 | 9.6% |
| Volatility target | target 1.0% | 0.0% | 0.0% | 3.8% | 0.2% | 0 of 38 | 3.8% |
| Volatility target | target 2.0% | 0.2% | 0.0% | 4.6% | -0.9% | 0 of 38 | 4.6% |
| Volatility target | target 2.5% *(fitted)* | 0.7% | 0.0% | 4.9% | -1.6% | 0 of 38 | 4.9% |
| Volatility target | target 3.0% | 1.5% | 0.1% | 5.3% | -2.3% | 1 of 38 | 5.3% |
| Volatility target | target 4.0% | 3.3% | 0.4% | 6.0% | -3.7% | 2 of 38 | 5.9% |
| Volatility target | target 5.0% | 5.1% | 1.2% | 6.6% | -5.1% | 2 of 38 | 6.5% |
| Volatility target | target 6.0% | 6.9% | 2.2% | 7.3% | -6.5% | 2 of 38 | 7.1% |
| Volatility target | target 7.0% | 8.6% | 3.2% | 7.8% | -7.8% | 3 of 38 | 7.7% |
| Volatility target | target 8.0% | 9.8% | 4.2% | 8.3% | -9.0% | 3 of 38 | 8.2% |
| Volatility target | target 9.0% | 10.8% | 5.1% | 8.8% | -10.1% | 3 of 38 | 8.6% |
| Volatility target | target 10.0% | 11.6% | 6.0% | 9.2% | -11.1% | 3 of 38 | 9.0% |
| Volatility target | target 11.0% | 12.2% | 6.6% | 9.5% | -11.9% | 4 of 38 | 9.3% |
| Volatility target | target 12.0% | 12.7% | 7.1% | 9.8% | -12.7% | 4 of 38 | 9.7% |
| Volatility target | target 13.0% | 13.0% | 7.5% | 10.0% | -13.3% | 4 of 38 | 9.9% |
| Volatility target | target 14.0% | 13.2% | 7.8% | 10.1% | -13.9% | 4 of 38 | 10.1% |
| Volatility target | target 15.0% | 13.3% | 8.0% | 10.3% | -14.3% | 5 of 38 | 10.3% |

</details>

## Lose at most 10% (calendar year)

For each chance you accept of a year past the limit, the option with the highest typical return whose chance is at or below it. *Extra return per point* compares each row with the row above.

| Accepted chance | Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) | Extra return per point |
|--:|---|---|--:|--:|--:|--:|--:|--:|--:|
| up to 0.5% | Floor rule (CPPI) | multiplier 4 | 0.0% | 0.0% | 7.1% | -5.6% | 0 of 38 | 7.5% | – |
| up to 1.0% | Floor rule (CPPI) | multiplier 5 | 0.7% | 0.0% | 8.0% | -7.2% | 0 of 38 | 8.5% | 1.22% |
| up to 2.0% | Floor rule (CPPI) | multiplier 5.5 *(fitted)* | 1.5% | 0.0% | 8.3% | -7.8% | 0 of 38 | 9.0% | 0.42% |
| up to 3.0% | Floor rule (CPPI) | multiplier 6 | 2.7% | 0.0% | 8.6% | -8.2% | 1 of 38 | 9.4% | 0.22% |
| up to 5.0% | Floor rule (CPPI) | multiplier 8 | 4.3% | 0.0% | 9.1% | -9.8% | 1 of 38 | 9.9% | 0.34% |
| up to 7.5% | Stocks + T-bills | 90% stocks | 7.2% | 2.8% | 10.4% | -13.7% | 4 of 38 | 10.6% | 0.44% |
| up to 10.0% | Stocks + T-bills | 100% stocks | 8.2% | 3.4% | 11.1% | -15.6% | 4 of 38 | 11.4% | 0.71% |

<details>
<summary>All options, 10% (calendar year)</summary>

| Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) |
|---|---|--:|--:|--:|--:|--:|--:|
| Stocks + T-bills | 5% stocks | 0.0% | 0.0% | 3.5% | 0.5% | 0 of 38 | 3.5% |
| Stocks + T-bills | 10% stocks | 0.0% | 0.0% | 4.0% | 0.3% | 0 of 38 | 3.9% |
| Stocks + T-bills | 15% stocks | 0.0% | 0.0% | 4.4% | -0.2% | 0 of 38 | 4.4% |
| Stocks + T-bills | 20% stocks | 0.1% | 0.0% | 4.8% | -1.0% | 0 of 38 | 4.8% |
| Stocks + T-bills | 25% stocks | 0.2% | 0.0% | 5.3% | -1.8% | 0 of 38 | 5.3% |
| Stocks + T-bills | 26% stocks *(fitted)* | 0.3% | 0.0% | 5.3% | -1.9% | 0 of 38 | 5.4% |
| Stocks + T-bills | 30% stocks | 0.6% | 0.0% | 5.7% | -2.6% | 1 of 38 | 5.7% |
| Stocks + T-bills | 35% stocks | 1.1% | 0.0% | 6.1% | -3.5% | 1 of 38 | 6.1% |
| Stocks + T-bills | 40% stocks | 1.7% | 0.1% | 6.5% | -4.4% | 1 of 38 | 6.6% |
| Stocks + T-bills | 45% stocks | 2.3% | 0.2% | 6.9% | -5.3% | 1 of 38 | 7.0% |
| Stocks + T-bills | 50% stocks | 2.8% | 0.4% | 7.3% | -6.2% | 2 of 38 | 7.4% |
| Stocks + T-bills | 55% stocks | 3.3% | 0.5% | 7.7% | -7.1% | 2 of 38 | 7.8% |
| Stocks + T-bills | 60% stocks | 3.9% | 0.8% | 8.1% | -8.0% | 3 of 38 | 8.2% |
| Stocks + T-bills | 65% stocks | 4.4% | 1.0% | 8.5% | -8.9% | 3 of 38 | 8.6% |
| Stocks + T-bills | 70% stocks | 5.0% | 1.3% | 8.9% | -9.9% | 3 of 38 | 9.0% |
| Stocks + T-bills | 75% stocks | 5.6% | 1.6% | 9.3% | -10.8% | 3 of 38 | 9.4% |
| Stocks + T-bills | 80% stocks | 6.1% | 2.0% | 9.7% | -11.8% | 3 of 38 | 9.8% |
| Stocks + T-bills | 85% stocks | 6.6% | 2.4% | 10.0% | -12.8% | 3 of 38 | 10.2% |
| Stocks + T-bills | 90% stocks | 7.2% | 2.8% | 10.4% | -13.7% | 4 of 38 | 10.6% |
| Stocks + T-bills | 95% stocks | 7.8% | 3.2% | 10.7% | -14.6% | 4 of 38 | 11.0% |
| Stocks + T-bills | 100% stocks | 8.2% | 3.4% | 11.1% | -15.6% | 4 of 38 | 11.4% |
| Floor rule (CPPI) | multiplier 1 | 0.0% | 0.0% | 4.1% | 0.1% | 0 of 38 | 4.1% |
| Floor rule (CPPI) | multiplier 2 | 0.0% | 0.0% | 5.1% | -1.4% | 0 of 38 | 5.2% |
| Floor rule (CPPI) | multiplier 3 | 0.0% | 0.0% | 6.1% | -3.4% | 0 of 38 | 6.3% |
| Floor rule (CPPI) | multiplier 4 | 0.0% | 0.0% | 7.1% | -5.6% | 0 of 38 | 7.5% |
| Floor rule (CPPI) | multiplier 5 | 0.7% | 0.0% | 8.0% | -7.2% | 0 of 38 | 8.5% |
| Floor rule (CPPI) | multiplier 5.5 *(fitted)* | 1.5% | 0.0% | 8.3% | -7.8% | 0 of 38 | 9.0% |
| Floor rule (CPPI) | multiplier 6 | 2.7% | 0.0% | 8.6% | -8.2% | 1 of 38 | 9.4% |
| Floor rule (CPPI) | multiplier 8 | 4.3% | 0.0% | 9.1% | -9.8% | 1 of 38 | 9.9% |
| Floor rule (CPPI) | multiplier 10 | 6.6% | 0.1% | 9.4% | -10.5% | 3 of 38 | 10.1% |
| Floor rule (CPPI) | multiplier 12 | 8.3% | 0.2% | 9.5% | -10.8% | 3 of 38 | 10.2% |
| Floor rule (CPPI) | multiplier 15 | 11.8% | 0.3% | 9.6% | -11.4% | 4 of 38 | 10.4% |
| 40%/60% stocks/bonds | – | 1.8% | 0.1% | 7.7% | -4.3% | 2 of 38 | 7.8% |
| 60%/40% stocks/bonds | – | 3.7% | 0.7% | 8.9% | -7.7% | 3 of 38 | 9.1% |
| Trend filter (10 months) | 10% stocks | 0.0% | 0.0% | 3.7% | 0.3% | 0 of 38 | 3.7% |
| Trend filter (10 months) | 20% stocks | 0.0% | 0.0% | 4.4% | -0.5% | 0 of 38 | 4.4% |
| Trend filter (10 months) | 30% stocks | 0.0% | 0.0% | 5.0% | -1.6% | 0 of 38 | 5.1% |
| Trend filter (10 months) | 40% stocks | 0.1% | 0.0% | 5.6% | -2.9% | 0 of 38 | 5.8% |
| Trend filter (10 months) | 50% stocks *(fitted)* | 0.4% | 0.0% | 6.2% | -4.2% | 0 of 38 | 6.4% |
| Trend filter (10 months) | 60% stocks | 1.0% | 0.0% | 6.8% | -5.5% | 1 of 38 | 7.1% |
| Trend filter (10 months) | 70% stocks | 2.1% | 0.0% | 7.3% | -6.9% | 1 of 38 | 7.7% |
| Trend filter (10 months) | 80% stocks | 3.3% | 0.1% | 7.9% | -8.3% | 2 of 38 | 8.4% |
| Trend filter (10 months) | 90% stocks | 4.7% | 0.3% | 8.4% | -9.7% | 2 of 38 | 9.0% |
| Trend filter (10 months) | 100% stocks | 6.3% | 0.6% | 9.0% | -11.2% | 2 of 38 | 9.6% |
| Volatility target | target 1.0% | 0.0% | 0.0% | 3.8% | 0.2% | 0 of 38 | 3.8% |
| Volatility target | target 2.0% | 0.0% | 0.0% | 4.6% | -0.9% | 0 of 38 | 4.6% |
| Volatility target | target 3.0% | 0.1% | 0.0% | 5.3% | -2.3% | 0 of 38 | 5.3% |
| Volatility target | target 4.0% | 0.4% | 0.0% | 6.0% | -3.7% | 0 of 38 | 5.9% |
| Volatility target | target 4.5% *(fitted)* | 0.8% | 0.0% | 6.3% | -4.5% | 0 of 38 | 6.2% |
| Volatility target | target 5.0% | 1.2% | 0.0% | 6.6% | -5.1% | 1 of 38 | 6.5% |
| Volatility target | target 6.0% | 2.2% | 0.1% | 7.3% | -6.5% | 1 of 38 | 7.1% |
| Volatility target | target 7.0% | 3.2% | 0.1% | 7.8% | -7.8% | 2 of 38 | 7.7% |
| Volatility target | target 8.0% | 4.2% | 0.3% | 8.3% | -9.0% | 2 of 38 | 8.2% |
| Volatility target | target 9.0% | 5.1% | 0.6% | 8.8% | -10.1% | 2 of 38 | 8.6% |
| Volatility target | target 10.0% | 6.0% | 1.0% | 9.2% | -11.1% | 2 of 38 | 9.0% |
| Volatility target | target 11.0% | 6.6% | 1.3% | 9.5% | -11.9% | 3 of 38 | 9.3% |
| Volatility target | target 12.0% | 7.1% | 1.7% | 9.8% | -12.7% | 3 of 38 | 9.7% |
| Volatility target | target 13.0% | 7.5% | 2.0% | 10.0% | -13.3% | 3 of 38 | 9.9% |
| Volatility target | target 14.0% | 7.8% | 2.4% | 10.1% | -13.9% | 3 of 38 | 10.1% |
| Volatility target | target 15.0% | 8.0% | 2.6% | 10.3% | -14.3% | 3 of 38 | 10.3% |

</details>

## Lose at most 15% (calendar year)

For each chance you accept of a year past the limit, the option with the highest typical return whose chance is at or below it. *Extra return per point* compares each row with the row above.

| Accepted chance | Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) | Extra return per point |
|--:|---|---|--:|--:|--:|--:|--:|--:|--:|
| up to 0.5% | Floor rule (CPPI) | multiplier 5 | 0.3% | 0.0% | 9.5% | -11.2% | 0 of 38 | 10.3% | – |
| up to 1.0% | Floor rule (CPPI) | multiplier 5.5 *(fitted)* | 0.9% | 0.0% | 9.7% | -11.7% | 0 of 38 | 10.6% | 0.44% |
| up to 2.0% | Floor rule (CPPI) | multiplier 6 | 1.9% | 0.0% | 9.9% | -12.2% | 1 of 38 | 10.6% | 0.17% |
| up to 3.0% | Floor rule (CPPI) | multiplier 8 | 3.0% | 0.0% | 10.0% | -14.1% | 1 of 38 | 10.4% | 0.15% |
| up to 5.0% | Stocks + T-bills | 95% stocks | 4.8% | 1.0% | 10.7% | -14.6% | 3 of 38 | 11.0% | 0.39% |
| up to 7.5% | Stocks + T-bills | 100% stocks | 5.3% | 1.1% | 11.1% | -15.6% | 3 of 38 | 11.4% | 0.79% |

<details>
<summary>All options, 15% (calendar year)</summary>

| Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) |
|---|---|--:|--:|--:|--:|--:|--:|
| Stocks + T-bills | 5% stocks | 0.0% | 0.0% | 3.5% | 0.5% | 0 of 38 | 3.5% |
| Stocks + T-bills | 10% stocks | 0.0% | 0.0% | 4.0% | 0.3% | 0 of 38 | 3.9% |
| Stocks + T-bills | 15% stocks | 0.0% | 0.0% | 4.4% | -0.2% | 0 of 38 | 4.4% |
| Stocks + T-bills | 20% stocks | 0.0% | 0.0% | 4.8% | -1.0% | 0 of 38 | 4.8% |
| Stocks + T-bills | 25% stocks | 0.0% | 0.0% | 5.3% | -1.8% | 0 of 38 | 5.3% |
| Stocks + T-bills | 30% stocks | 0.1% | 0.0% | 5.7% | -2.6% | 0 of 38 | 5.7% |
| Stocks + T-bills | 35% stocks | 0.2% | 0.0% | 6.1% | -3.5% | 0 of 38 | 6.1% |
| Stocks + T-bills | 39% stocks *(fitted)* | 0.4% | 0.0% | 6.4% | -4.2% | 0 of 38 | 6.5% |
| Stocks + T-bills | 40% stocks | 0.4% | 0.0% | 6.5% | -4.4% | 1 of 38 | 6.6% |
| Stocks + T-bills | 45% stocks | 0.8% | 0.0% | 6.9% | -5.3% | 1 of 38 | 7.0% |
| Stocks + T-bills | 50% stocks | 1.1% | 0.0% | 7.3% | -6.2% | 1 of 38 | 7.4% |
| Stocks + T-bills | 55% stocks | 1.5% | 0.0% | 7.7% | -7.1% | 1 of 38 | 7.8% |
| Stocks + T-bills | 60% stocks | 1.9% | 0.1% | 8.1% | -8.0% | 1 of 38 | 8.2% |
| Stocks + T-bills | 65% stocks | 2.4% | 0.1% | 8.5% | -8.9% | 1 of 38 | 8.6% |
| Stocks + T-bills | 70% stocks | 2.8% | 0.2% | 8.9% | -9.9% | 1 of 38 | 9.0% |
| Stocks + T-bills | 75% stocks | 3.2% | 0.3% | 9.3% | -10.8% | 2 of 38 | 9.4% |
| Stocks + T-bills | 80% stocks | 3.6% | 0.4% | 9.7% | -11.8% | 2 of 38 | 9.8% |
| Stocks + T-bills | 85% stocks | 4.0% | 0.6% | 10.0% | -12.8% | 3 of 38 | 10.2% |
| Stocks + T-bills | 90% stocks | 4.4% | 0.8% | 10.4% | -13.7% | 3 of 38 | 10.6% |
| Stocks + T-bills | 95% stocks | 4.8% | 1.0% | 10.7% | -14.6% | 3 of 38 | 11.0% |
| Stocks + T-bills | 100% stocks | 5.3% | 1.1% | 11.1% | -15.6% | 3 of 38 | 11.4% |
| Floor rule (CPPI) | multiplier 1 | 0.0% | 0.0% | 4.5% | -0.4% | 0 of 38 | 4.6% |
| Floor rule (CPPI) | multiplier 2 | 0.0% | 0.0% | 6.0% | -3.1% | 0 of 38 | 6.1% |
| Floor rule (CPPI) | multiplier 3 | 0.0% | 0.0% | 7.4% | -6.2% | 0 of 38 | 7.8% |
| Floor rule (CPPI) | multiplier 4 | 0.0% | 0.0% | 8.6% | -9.3% | 0 of 38 | 9.3% |
| Floor rule (CPPI) | multiplier 5 | 0.3% | 0.0% | 9.5% | -11.2% | 0 of 38 | 10.3% |
| Floor rule (CPPI) | multiplier 5.5 *(fitted)* | 0.9% | 0.0% | 9.7% | -11.7% | 0 of 38 | 10.6% |
| Floor rule (CPPI) | multiplier 6 | 1.9% | 0.0% | 9.9% | -12.2% | 1 of 38 | 10.6% |
| Floor rule (CPPI) | multiplier 8 | 3.0% | 0.0% | 10.0% | -14.1% | 1 of 38 | 10.4% |
| Floor rule (CPPI) | multiplier 10 | 4.9% | 0.0% | 10.0% | -15.0% | 3 of 38 | 10.2% |
| Floor rule (CPPI) | multiplier 12 | 5.8% | 0.0% | 10.1% | -15.3% | 3 of 38 | 10.1% |
| Floor rule (CPPI) | multiplier 15 | 8.0% | 0.0% | 10.1% | -15.9% | 3 of 38 | 10.0% |
| 40%/60% stocks/bonds | – | 0.5% | 0.0% | 7.7% | -4.3% | 0 of 38 | 7.8% |
| 60%/40% stocks/bonds | – | 1.8% | 0.1% | 8.9% | -7.7% | 2 of 38 | 9.1% |
| Trend filter (10 months) | 10% stocks | 0.0% | 0.0% | 3.7% | 0.3% | 0 of 38 | 3.7% |
| Trend filter (10 months) | 20% stocks | 0.0% | 0.0% | 4.4% | -0.5% | 0 of 38 | 4.4% |
| Trend filter (10 months) | 30% stocks | 0.0% | 0.0% | 5.0% | -1.6% | 0 of 38 | 5.1% |
| Trend filter (10 months) | 40% stocks | 0.0% | 0.0% | 5.6% | -2.9% | 0 of 38 | 5.8% |
| Trend filter (10 months) | 50% stocks | 0.0% | 0.0% | 6.2% | -4.2% | 0 of 38 | 6.4% |
| Trend filter (10 months) | 60% stocks | 0.1% | 0.0% | 6.8% | -5.5% | 0 of 38 | 7.1% |
| Trend filter (10 months) | 70% stocks | 0.4% | 0.0% | 7.3% | -6.9% | 0 of 38 | 7.7% |
| Trend filter (10 months) | 73% stocks *(fitted)* | 0.4% | 0.0% | 7.5% | -7.3% | 0 of 38 | 7.9% |
| Trend filter (10 months) | 80% stocks | 0.8% | 0.0% | 7.9% | -8.3% | 1 of 38 | 8.4% |
| Trend filter (10 months) | 90% stocks | 1.4% | 0.0% | 8.4% | -9.7% | 1 of 38 | 9.0% |
| Trend filter (10 months) | 100% stocks | 2.2% | 0.0% | 9.0% | -11.2% | 1 of 38 | 9.6% |
| Volatility target | target 1.0% | 0.0% | 0.0% | 3.8% | 0.2% | 0 of 38 | 3.8% |
| Volatility target | target 2.0% | 0.0% | 0.0% | 4.6% | -0.9% | 0 of 38 | 4.6% |
| Volatility target | target 3.0% | 0.0% | 0.0% | 5.3% | -2.3% | 0 of 38 | 5.3% |
| Volatility target | target 4.0% | 0.0% | 0.0% | 6.0% | -3.7% | 0 of 38 | 5.9% |
| Volatility target | target 5.0% | 0.1% | 0.0% | 6.6% | -5.1% | 0 of 38 | 6.5% |
| Volatility target | target 6.0% | 0.5% | 0.0% | 7.3% | -6.5% | 0 of 38 | 7.1% |
| Volatility target | target 6.5% *(fitted)* | 0.7% | 0.0% | 7.6% | -7.2% | 0 of 38 | 7.5% |
| Volatility target | target 7.0% | 1.0% | 0.0% | 7.8% | -7.8% | 1 of 38 | 7.7% |
| Volatility target | target 8.0% | 1.6% | 0.0% | 8.3% | -9.0% | 1 of 38 | 8.2% |
| Volatility target | target 9.0% | 2.2% | 0.0% | 8.8% | -10.1% | 2 of 38 | 8.6% |
| Volatility target | target 10.0% | 2.7% | 0.0% | 9.2% | -11.1% | 2 of 38 | 9.0% |
| Volatility target | target 11.0% | 3.3% | 0.1% | 9.5% | -11.9% | 2 of 38 | 9.3% |
| Volatility target | target 12.0% | 3.6% | 0.1% | 9.8% | -12.7% | 2 of 38 | 9.7% |
| Volatility target | target 13.0% | 4.1% | 0.2% | 10.0% | -13.3% | 2 of 38 | 9.9% |
| Volatility target | target 14.0% | 4.3% | 0.3% | 10.1% | -13.9% | 2 of 38 | 10.1% |
| Volatility target | target 15.0% | 4.6% | 0.4% | 10.3% | -14.3% | 2 of 38 | 10.3% |

</details>

## Lose at most 5% (any 12 months)

For each chance you accept of a year past the limit, the option with the highest typical return whose chance is at or below it. *Extra return per point* compares each row with the row above.

| Accepted chance | Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) | Extra return per point |
|--:|---|---|--:|--:|--:|--:|--:|--:|--:|
| up to 0.5% | Floor rule (CPPI) | multiplier 8 | 0.5% | 0.0% | 5.5% | -2.8% | 1 of 455 | 5.4% | – |
| up to 2.0% | Floor rule (CPPI) | multiplier 10 | 1.3% | 0.0% | 5.8% | -3.5% | 3 of 455 | 5.7% | 0.42% |
| up to 3.0% | Floor rule (CPPI) | multiplier 12 | 2.2% | 0.1% | 6.1% | -4.1% | 4 of 455 | 5.8% | 0.36% |
| up to 5.0% | 40%/60% stocks/bonds | – | 4.5% | 1.8% | 7.7% | -4.3% | 24 of 455 | 7.8% | 0.67% |
| up to 7.5% | 60%/40% stocks/bonds | – | 7.2% | 3.7% | 8.9% | -7.7% | 40 of 455 | 9.1% | 0.45% |
| up to 10.0% | Stocks + T-bills | 75% stocks | 9.8% | 5.6% | 9.3% | -10.8% | 51 of 455 | 9.4% | 0.14% |

<details>
<summary>All options, 5% (any 12 months)</summary>

| Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) |
|---|---|--:|--:|--:|--:|--:|--:|
| Stocks + T-bills | 5% stocks | 0.0% | 0.0% | 3.5% | 0.5% | 0 of 455 | 3.5% |
| Stocks + T-bills | 10% stocks | 0.0% | 0.0% | 4.0% | 0.3% | 0 of 455 | 3.9% |
| Stocks + T-bills | 11% stocks *(fitted)* | 0.1% | 0.0% | 4.1% | 0.2% | 0 of 455 | 4.0% |
| Stocks + T-bills | 15% stocks | 0.4% | 0.0% | 4.4% | -0.2% | 5 of 455 | 4.4% |
| Stocks + T-bills | 20% stocks | 1.1% | 0.1% | 4.8% | -1.0% | 8 of 455 | 4.8% |
| Stocks + T-bills | 25% stocks | 2.0% | 0.2% | 5.3% | -1.8% | 10 of 455 | 5.3% |
| Stocks + T-bills | 30% stocks | 2.8% | 0.6% | 5.7% | -2.6% | 19 of 455 | 5.7% |
| Stocks + T-bills | 35% stocks | 3.6% | 1.1% | 6.1% | -3.5% | 24 of 455 | 6.1% |
| Stocks + T-bills | 40% stocks | 4.4% | 1.7% | 6.5% | -4.4% | 28 of 455 | 6.6% |
| Stocks + T-bills | 45% stocks | 5.3% | 2.3% | 6.9% | -5.3% | 30 of 455 | 7.0% |
| Stocks + T-bills | 50% stocks | 6.1% | 2.8% | 7.3% | -6.2% | 35 of 455 | 7.4% |
| Stocks + T-bills | 55% stocks | 6.9% | 3.3% | 7.7% | -7.1% | 39 of 455 | 7.8% |
| Stocks + T-bills | 60% stocks | 7.7% | 3.9% | 8.1% | -8.0% | 42 of 455 | 8.2% |
| Stocks + T-bills | 65% stocks | 8.5% | 4.4% | 8.5% | -8.9% | 44 of 455 | 8.6% |
| Stocks + T-bills | 70% stocks | 9.2% | 5.0% | 8.9% | -9.9% | 46 of 455 | 9.0% |
| Stocks + T-bills | 75% stocks | 9.8% | 5.6% | 9.3% | -10.8% | 51 of 455 | 9.4% |
| Stocks + T-bills | 80% stocks | 10.6% | 6.1% | 9.7% | -11.8% | 53 of 455 | 9.8% |
| Stocks + T-bills | 85% stocks | 11.2% | 6.6% | 10.0% | -12.8% | 58 of 455 | 10.2% |
| Stocks + T-bills | 90% stocks | 11.7% | 7.2% | 10.4% | -13.7% | 58 of 455 | 10.6% |
| Stocks + T-bills | 95% stocks | 12.3% | 7.8% | 10.7% | -14.6% | 58 of 455 | 11.0% |
| Stocks + T-bills | 100% stocks | 12.8% | 8.2% | 11.1% | -15.6% | 60 of 455 | 11.4% |
| Floor rule (CPPI) | multiplier 1 | 0.0% | 0.0% | 3.5% | 0.5% | 0 of 455 | 3.5% |
| Floor rule (CPPI) | multiplier 2 | 0.0% | 0.0% | 3.9% | 0.3% | 0 of 455 | 3.9% |
| Floor rule (CPPI) | multiplier 3 | 0.0% | 0.0% | 4.3% | -0.2% | 0 of 455 | 4.2% |
| Floor rule (CPPI) | multiplier 4 | 0.0% | 0.0% | 4.6% | -0.7% | 0 of 455 | 4.6% |
| Floor rule (CPPI) | multiplier 5 | 0.0% | 0.0% | 4.9% | -1.3% | 0 of 455 | 4.9% |
| Floor rule (CPPI) | multiplier 5.25 *(fitted)* | 0.0% | 0.0% | 5.0% | -1.4% | 0 of 455 | 5.0% |
| Floor rule (CPPI) | multiplier 6 | 0.1% | 0.0% | 5.1% | -1.8% | 1 of 455 | 5.1% |
| Floor rule (CPPI) | multiplier 8 | 0.5% | 0.0% | 5.5% | -2.8% | 1 of 455 | 5.4% |
| Floor rule (CPPI) | multiplier 10 | 1.3% | 0.0% | 5.8% | -3.5% | 3 of 455 | 5.7% |
| Floor rule (CPPI) | multiplier 12 | 2.2% | 0.1% | 6.1% | -4.1% | 4 of 455 | 5.8% |
| Floor rule (CPPI) | multiplier 15 | 4.5% | 0.3% | 6.4% | -4.8% | 32 of 455 | 5.8% |
| 40%/60% stocks/bonds | – | 4.5% | 1.8% | 7.7% | -4.3% | 24 of 455 | 7.8% |
| 60%/40% stocks/bonds | – | 7.2% | 3.7% | 8.9% | -7.7% | 40 of 455 | 9.1% |
| Trend filter (10 months) | 10% stocks | 0.0% | 0.0% | 3.7% | 0.3% | 0 of 455 | 3.7% |
| Trend filter (10 months) | 20% stocks | 0.0% | 0.0% | 4.4% | -0.5% | 0 of 455 | 4.4% |
| Trend filter (10 months) | 28% stocks *(fitted)* | 0.3% | 0.0% | 4.9% | -1.4% | 0 of 455 | 5.0% |
| Trend filter (10 months) | 30% stocks | 0.4% | 0.0% | 5.0% | -1.6% | 1 of 455 | 5.1% |
| Trend filter (10 months) | 40% stocks | 1.7% | 0.1% | 5.6% | -2.9% | 3 of 455 | 5.8% |
| Trend filter (10 months) | 50% stocks | 3.7% | 0.4% | 6.2% | -4.2% | 12 of 455 | 6.4% |
| Trend filter (10 months) | 60% stocks | 6.0% | 1.0% | 6.8% | -5.5% | 20 of 455 | 7.1% |
| Trend filter (10 months) | 70% stocks | 8.3% | 2.1% | 7.3% | -6.9% | 25 of 455 | 7.7% |
| Trend filter (10 months) | 80% stocks | 10.9% | 3.3% | 7.9% | -8.3% | 28 of 455 | 8.4% |
| Trend filter (10 months) | 90% stocks | 13.0% | 4.7% | 8.4% | -9.7% | 32 of 455 | 9.0% |
| Trend filter (10 months) | 100% stocks | 14.8% | 6.3% | 9.0% | -11.2% | 35 of 455 | 9.6% |
| Volatility target | target 1.0% | 0.0% | 0.0% | 3.8% | 0.2% | 0 of 455 | 3.8% |
| Volatility target | target 2.0% *(fitted)* | 0.2% | 0.0% | 4.6% | -0.9% | 0 of 455 | 4.6% |
| Volatility target | target 3.0% | 1.5% | 0.1% | 5.3% | -2.3% | 8 of 455 | 5.3% |
| Volatility target | target 4.0% | 3.3% | 0.4% | 6.0% | -3.7% | 17 of 455 | 5.9% |
| Volatility target | target 5.0% | 5.1% | 1.2% | 6.6% | -5.1% | 22 of 455 | 6.5% |
| Volatility target | target 6.0% | 6.9% | 2.2% | 7.3% | -6.5% | 31 of 455 | 7.1% |
| Volatility target | target 7.0% | 8.6% | 3.2% | 7.8% | -7.8% | 36 of 455 | 7.7% |
| Volatility target | target 8.0% | 9.8% | 4.2% | 8.3% | -9.0% | 39 of 455 | 8.2% |
| Volatility target | target 9.0% | 10.8% | 5.1% | 8.8% | -10.1% | 41 of 455 | 8.6% |
| Volatility target | target 10.0% | 11.6% | 6.0% | 9.2% | -11.1% | 42 of 455 | 9.0% |
| Volatility target | target 11.0% | 12.2% | 6.6% | 9.5% | -11.9% | 47 of 455 | 9.3% |
| Volatility target | target 12.0% | 12.7% | 7.1% | 9.8% | -12.7% | 49 of 455 | 9.7% |
| Volatility target | target 13.0% | 13.0% | 7.5% | 10.0% | -13.3% | 50 of 455 | 9.9% |
| Volatility target | target 14.0% | 13.2% | 7.8% | 10.1% | -13.9% | 55 of 455 | 10.1% |
| Volatility target | target 15.0% | 13.3% | 8.0% | 10.3% | -14.3% | 57 of 455 | 10.3% |

</details>

## Lose at most 10% (any 12 months)

For each chance you accept of a year past the limit, the option with the highest typical return whose chance is at or below it. *Extra return per point* compares each row with the row above.

| Accepted chance | Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) | Extra return per point |
|--:|---|---|--:|--:|--:|--:|--:|--:|--:|
| up to 0.5% | Floor rule (CPPI) | multiplier 6 | 0.2% | 0.0% | 6.9% | -5.5% | 1 of 455 | 7.0% | – |
| up to 1.0% | Floor rule (CPPI) | multiplier 8 | 0.9% | 0.0% | 7.5% | -7.4% | 1 of 455 | 7.4% | 0.79% |
| up to 2.0% | 40%/60% stocks/bonds | – | 1.8% | 0.1% | 7.7% | -4.3% | 14 of 455 | 7.8% | 0.25% |
| up to 3.0% | Floor rule (CPPI) | multiplier 10 | 2.1% | 0.0% | 8.1% | -8.6% | 5 of 455 | 7.8% | 1.04% |
| up to 5.0% | 60%/40% stocks/bonds | – | 3.7% | 0.7% | 8.9% | -7.7% | 25 of 455 | 9.1% | 0.55% |
| up to 7.5% | Stocks + T-bills | 90% stocks | 7.2% | 2.8% | 10.4% | -13.7% | 39 of 455 | 10.6% | 0.42% |
| up to 10.0% | Stocks + T-bills | 100% stocks | 8.2% | 3.4% | 11.1% | -15.6% | 44 of 455 | 11.4% | 0.71% |

<details>
<summary>All options, 10% (any 12 months)</summary>

| Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) |
|---|---|--:|--:|--:|--:|--:|--:|
| Stocks + T-bills | 5% stocks | 0.0% | 0.0% | 3.5% | 0.5% | 0 of 455 | 3.5% |
| Stocks + T-bills | 10% stocks | 0.0% | 0.0% | 4.0% | 0.3% | 0 of 455 | 3.9% |
| Stocks + T-bills | 15% stocks | 0.0% | 0.0% | 4.4% | -0.2% | 0 of 455 | 4.4% |
| Stocks + T-bills | 20% stocks | 0.1% | 0.0% | 4.8% | -1.0% | 0 of 455 | 4.8% |
| Stocks + T-bills | 21% stocks *(fitted)* | 0.1% | 0.0% | 4.9% | -1.2% | 0 of 455 | 4.9% |
| Stocks + T-bills | 25% stocks | 0.2% | 0.0% | 5.3% | -1.8% | 1 of 455 | 5.3% |
| Stocks + T-bills | 30% stocks | 0.6% | 0.0% | 5.7% | -2.6% | 7 of 455 | 5.7% |
| Stocks + T-bills | 35% stocks | 1.1% | 0.0% | 6.1% | -3.5% | 8 of 455 | 6.1% |
| Stocks + T-bills | 40% stocks | 1.7% | 0.1% | 6.5% | -4.4% | 9 of 455 | 6.6% |
| Stocks + T-bills | 45% stocks | 2.3% | 0.2% | 6.9% | -5.3% | 12 of 455 | 7.0% |
| Stocks + T-bills | 50% stocks | 2.8% | 0.4% | 7.3% | -6.2% | 18 of 455 | 7.4% |
| Stocks + T-bills | 55% stocks | 3.3% | 0.5% | 7.7% | -7.1% | 20 of 455 | 7.8% |
| Stocks + T-bills | 60% stocks | 3.9% | 0.8% | 8.1% | -8.0% | 25 of 455 | 8.2% |
| Stocks + T-bills | 65% stocks | 4.4% | 1.0% | 8.5% | -8.9% | 26 of 455 | 8.6% |
| Stocks + T-bills | 70% stocks | 5.0% | 1.3% | 8.9% | -9.9% | 28 of 455 | 9.0% |
| Stocks + T-bills | 75% stocks | 5.6% | 1.6% | 9.3% | -10.8% | 30 of 455 | 9.4% |
| Stocks + T-bills | 80% stocks | 6.1% | 2.0% | 9.7% | -11.8% | 36 of 455 | 9.8% |
| Stocks + T-bills | 85% stocks | 6.6% | 2.4% | 10.0% | -12.8% | 37 of 455 | 10.2% |
| Stocks + T-bills | 90% stocks | 7.2% | 2.8% | 10.4% | -13.7% | 39 of 455 | 10.6% |
| Stocks + T-bills | 95% stocks | 7.8% | 3.2% | 10.7% | -14.6% | 44 of 455 | 11.0% |
| Stocks + T-bills | 100% stocks | 8.2% | 3.4% | 11.1% | -15.6% | 44 of 455 | 11.4% |
| Floor rule (CPPI) | multiplier 1 | 0.0% | 0.0% | 4.0% | 0.3% | 0 of 455 | 3.9% |
| Floor rule (CPPI) | multiplier 2 | 0.0% | 0.0% | 4.7% | -0.9% | 0 of 455 | 4.7% |
| Floor rule (CPPI) | multiplier 3 | 0.0% | 0.0% | 5.4% | -2.2% | 0 of 455 | 5.4% |
| Floor rule (CPPI) | multiplier 4 | 0.0% | 0.0% | 6.0% | -3.4% | 0 of 455 | 6.1% |
| Floor rule (CPPI) | multiplier 5 | 0.0% | 0.0% | 6.5% | -4.6% | 0 of 455 | 6.6% |
| Floor rule (CPPI) | multiplier 5.5 *(fitted)* | 0.0% | 0.0% | 6.7% | -5.0% | 0 of 455 | 6.8% |
| Floor rule (CPPI) | multiplier 6 | 0.2% | 0.0% | 6.9% | -5.5% | 1 of 455 | 7.0% |
| Floor rule (CPPI) | multiplier 8 | 0.9% | 0.0% | 7.5% | -7.4% | 1 of 455 | 7.4% |
| Floor rule (CPPI) | multiplier 10 | 2.1% | 0.0% | 8.1% | -8.6% | 5 of 455 | 7.8% |
| Floor rule (CPPI) | multiplier 12 | 3.3% | 0.1% | 8.3% | -9.3% | 12 of 455 | 8.2% |
| Floor rule (CPPI) | multiplier 15 | 4.6% | 0.2% | 8.6% | -9.8% | 27 of 455 | 8.0% |
| 40%/60% stocks/bonds | – | 1.8% | 0.1% | 7.7% | -4.3% | 14 of 455 | 7.8% |
| 60%/40% stocks/bonds | – | 3.7% | 0.7% | 8.9% | -7.7% | 25 of 455 | 9.1% |
| Trend filter (10 months) | 10% stocks | 0.0% | 0.0% | 3.7% | 0.3% | 0 of 455 | 3.7% |
| Trend filter (10 months) | 20% stocks | 0.0% | 0.0% | 4.4% | -0.5% | 0 of 455 | 4.4% |
| Trend filter (10 months) | 30% stocks | 0.0% | 0.0% | 5.0% | -1.6% | 0 of 455 | 5.1% |
| Trend filter (10 months) | 40% stocks | 0.1% | 0.0% | 5.6% | -2.9% | 0 of 455 | 5.8% |
| Trend filter (10 months) | 50% stocks *(fitted)* | 0.4% | 0.0% | 6.2% | -4.2% | 0 of 455 | 6.4% |
| Trend filter (10 months) | 60% stocks | 1.0% | 0.0% | 6.8% | -5.5% | 1 of 455 | 7.1% |
| Trend filter (10 months) | 70% stocks | 2.1% | 0.0% | 7.3% | -6.9% | 4 of 455 | 7.7% |
| Trend filter (10 months) | 80% stocks | 3.3% | 0.1% | 7.9% | -8.3% | 8 of 455 | 8.4% |
| Trend filter (10 months) | 90% stocks | 4.7% | 0.3% | 8.4% | -9.7% | 14 of 455 | 9.0% |
| Trend filter (10 months) | 100% stocks | 6.3% | 0.6% | 9.0% | -11.2% | 20 of 455 | 9.6% |
| Volatility target | target 1.0% | 0.0% | 0.0% | 3.8% | 0.2% | 0 of 455 | 3.8% |
| Volatility target | target 2.0% | 0.0% | 0.0% | 4.6% | -0.9% | 0 of 455 | 4.6% |
| Volatility target | target 3.0% | 0.1% | 0.0% | 5.3% | -2.3% | 0 of 455 | 5.3% |
| Volatility target | target 4.0% *(fitted)* | 0.4% | 0.0% | 6.0% | -3.7% | 0 of 455 | 5.9% |
| Volatility target | target 5.0% | 1.2% | 0.0% | 6.6% | -5.1% | 6 of 455 | 6.5% |
| Volatility target | target 6.0% | 2.2% | 0.1% | 7.3% | -6.5% | 9 of 455 | 7.1% |
| Volatility target | target 7.0% | 3.2% | 0.1% | 7.8% | -7.8% | 15 of 455 | 7.7% |
| Volatility target | target 8.0% | 4.2% | 0.3% | 8.3% | -9.0% | 18 of 455 | 8.2% |
| Volatility target | target 9.0% | 5.1% | 0.6% | 8.8% | -10.1% | 25 of 455 | 8.6% |
| Volatility target | target 10.0% | 6.0% | 1.0% | 9.2% | -11.1% | 28 of 455 | 9.0% |
| Volatility target | target 11.0% | 6.6% | 1.3% | 9.5% | -11.9% | 29 of 455 | 9.3% |
| Volatility target | target 12.0% | 7.1% | 1.7% | 9.8% | -12.7% | 31 of 455 | 9.7% |
| Volatility target | target 13.0% | 7.5% | 2.0% | 10.0% | -13.3% | 31 of 455 | 9.9% |
| Volatility target | target 14.0% | 7.8% | 2.4% | 10.1% | -13.9% | 34 of 455 | 10.1% |
| Volatility target | target 15.0% | 8.0% | 2.6% | 10.3% | -14.3% | 35 of 455 | 10.3% |

</details>

## Lose at most 15% (any 12 months)

For each chance you accept of a year past the limit, the option with the highest typical return whose chance is at or below it. *Extra return per point* compares each row with the row above.

| Accepted chance | Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) | Extra return per point |
|--:|---|---|--:|--:|--:|--:|--:|--:|--:|
| up to 0.5% | Floor rule (CPPI) | multiplier 6 | 0.4% | 0.0% | 8.6% | -9.3% | 1 of 455 | 8.8% | – |
| up to 2.0% | Floor rule (CPPI) | multiplier 10 | 2.0% | 0.0% | 9.1% | -12.7% | 4 of 455 | 9.3% | 0.33% |
| up to 3.0% | Volatility target | target 10.0% | 2.7% | 0.0% | 9.2% | -11.1% | 15 of 455 | 9.0% | 0.08% |
| up to 5.0% | Stocks + T-bills | 95% stocks | 4.8% | 1.0% | 10.7% | -14.6% | 27 of 455 | 11.0% | 0.74% |
| up to 7.5% | Stocks + T-bills | 100% stocks | 5.3% | 1.1% | 11.1% | -15.6% | 29 of 455 | 11.4% | 0.79% |

<details>
<summary>All options, 15% (any 12 months)</summary>

| Rule | Setting | Chance of a year past the limit | Chance past twice the limit | Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) | Actual return/yr (in-sample) |
|---|---|--:|--:|--:|--:|--:|--:|
| Stocks + T-bills | 5% stocks | 0.0% | 0.0% | 3.5% | 0.5% | 0 of 455 | 3.5% |
| Stocks + T-bills | 10% stocks | 0.0% | 0.0% | 4.0% | 0.3% | 0 of 455 | 3.9% |
| Stocks + T-bills | 15% stocks | 0.0% | 0.0% | 4.4% | -0.2% | 0 of 455 | 4.4% |
| Stocks + T-bills | 20% stocks | 0.0% | 0.0% | 4.8% | -1.0% | 0 of 455 | 4.8% |
| Stocks + T-bills | 25% stocks | 0.0% | 0.0% | 5.3% | -1.8% | 0 of 455 | 5.3% |
| Stocks + T-bills | 30% stocks | 0.1% | 0.0% | 5.7% | -2.6% | 0 of 455 | 5.7% |
| Stocks + T-bills | 31% stocks *(fitted)* | 0.1% | 0.0% | 5.8% | -2.8% | 0 of 455 | 5.8% |
| Stocks + T-bills | 35% stocks | 0.2% | 0.0% | 6.1% | -3.5% | 1 of 455 | 6.1% |
| Stocks + T-bills | 40% stocks | 0.4% | 0.0% | 6.5% | -4.4% | 5 of 455 | 6.6% |
| Stocks + T-bills | 45% stocks | 0.8% | 0.0% | 6.9% | -5.3% | 7 of 455 | 7.0% |
| Stocks + T-bills | 50% stocks | 1.1% | 0.0% | 7.3% | -6.2% | 8 of 455 | 7.4% |
| Stocks + T-bills | 55% stocks | 1.5% | 0.0% | 7.7% | -7.1% | 8 of 455 | 7.8% |
| Stocks + T-bills | 60% stocks | 1.9% | 0.1% | 8.1% | -8.0% | 9 of 455 | 8.2% |
| Stocks + T-bills | 65% stocks | 2.4% | 0.1% | 8.5% | -8.9% | 13 of 455 | 8.6% |
| Stocks + T-bills | 70% stocks | 2.8% | 0.2% | 8.9% | -9.9% | 17 of 455 | 9.0% |
| Stocks + T-bills | 75% stocks | 3.2% | 0.3% | 9.3% | -10.8% | 20 of 455 | 9.4% |
| Stocks + T-bills | 80% stocks | 3.6% | 0.4% | 9.7% | -11.8% | 21 of 455 | 9.8% |
| Stocks + T-bills | 85% stocks | 4.0% | 0.6% | 10.0% | -12.8% | 25 of 455 | 10.2% |
| Stocks + T-bills | 90% stocks | 4.4% | 0.8% | 10.4% | -13.7% | 25 of 455 | 10.6% |
| Stocks + T-bills | 95% stocks | 4.8% | 1.0% | 10.7% | -14.6% | 27 of 455 | 11.0% |
| Stocks + T-bills | 100% stocks | 5.3% | 1.1% | 11.1% | -15.6% | 29 of 455 | 11.4% |
| Floor rule (CPPI) | multiplier 1 | 0.0% | 0.0% | 4.4% | -0.2% | 0 of 455 | 4.3% |
| Floor rule (CPPI) | multiplier 2 | 0.0% | 0.0% | 5.5% | -2.3% | 0 of 455 | 5.5% |
| Floor rule (CPPI) | multiplier 3 | 0.0% | 0.0% | 6.5% | -4.5% | 0 of 455 | 6.6% |
| Floor rule (CPPI) | multiplier 4 | 0.0% | 0.0% | 7.3% | -6.3% | 0 of 455 | 7.5% |
| Floor rule (CPPI) | multiplier 5 | 0.0% | 0.0% | 8.0% | -8.0% | 0 of 455 | 8.3% |
| Floor rule (CPPI) | multiplier 5.5 *(fitted)* | 0.2% | 0.0% | 8.3% | -8.7% | 0 of 455 | 8.6% |
| Floor rule (CPPI) | multiplier 6 | 0.4% | 0.0% | 8.6% | -9.3% | 1 of 455 | 8.8% |
| Floor rule (CPPI) | multiplier 8 | 1.3% | 0.0% | 9.0% | -11.7% | 1 of 455 | 9.1% |
| Floor rule (CPPI) | multiplier 10 | 2.0% | 0.0% | 9.1% | -12.7% | 4 of 455 | 9.3% |
| Floor rule (CPPI) | multiplier 12 | 2.7% | 0.0% | 9.1% | -13.5% | 5 of 455 | 9.3% |
| Floor rule (CPPI) | multiplier 15 | 3.9% | 0.0% | 9.1% | -14.4% | 12 of 455 | 9.3% |
| 40%/60% stocks/bonds | – | 0.5% | 0.0% | 7.7% | -4.3% | 5 of 455 | 7.8% |
| 60%/40% stocks/bonds | – | 1.8% | 0.1% | 8.9% | -7.7% | 9 of 455 | 9.1% |
| Trend filter (10 months) | 10% stocks | 0.0% | 0.0% | 3.7% | 0.3% | 0 of 455 | 3.7% |
| Trend filter (10 months) | 20% stocks | 0.0% | 0.0% | 4.4% | -0.5% | 0 of 455 | 4.4% |
| Trend filter (10 months) | 30% stocks | 0.0% | 0.0% | 5.0% | -1.6% | 0 of 455 | 5.1% |
| Trend filter (10 months) | 40% stocks | 0.0% | 0.0% | 5.6% | -2.9% | 0 of 455 | 5.8% |
| Trend filter (10 months) | 50% stocks | 0.0% | 0.0% | 6.2% | -4.2% | 0 of 455 | 6.4% |
| Trend filter (10 months) | 60% stocks | 0.1% | 0.0% | 6.8% | -5.5% | 0 of 455 | 7.1% |
| Trend filter (10 months) | 69% stocks *(fitted)* | 0.3% | 0.0% | 7.3% | -6.8% | 0 of 455 | 7.7% |
| Trend filter (10 months) | 70% stocks | 0.4% | 0.0% | 7.3% | -6.9% | 0 of 455 | 7.7% |
| Trend filter (10 months) | 80% stocks | 0.8% | 0.0% | 7.9% | -8.3% | 1 of 455 | 8.4% |
| Trend filter (10 months) | 90% stocks | 1.4% | 0.0% | 8.4% | -9.7% | 1 of 455 | 9.0% |
| Trend filter (10 months) | 100% stocks | 2.2% | 0.0% | 9.0% | -11.2% | 5 of 455 | 9.6% |
| Volatility target | target 1.0% | 0.0% | 0.0% | 3.8% | 0.2% | 0 of 455 | 3.8% |
| Volatility target | target 2.0% | 0.0% | 0.0% | 4.6% | -0.9% | 0 of 455 | 4.6% |
| Volatility target | target 3.0% | 0.0% | 0.0% | 5.3% | -2.3% | 0 of 455 | 5.3% |
| Volatility target | target 4.0% | 0.0% | 0.0% | 6.0% | -3.7% | 0 of 455 | 5.9% |
| Volatility target | target 5.0% | 0.1% | 0.0% | 6.6% | -5.1% | 0 of 455 | 6.5% |
| Volatility target | target 6.0% *(fitted)* | 0.5% | 0.0% | 7.3% | -6.5% | 0 of 455 | 7.1% |
| Volatility target | target 7.0% | 1.0% | 0.0% | 7.8% | -7.8% | 4 of 455 | 7.7% |
| Volatility target | target 8.0% | 1.6% | 0.0% | 8.3% | -9.0% | 8 of 455 | 8.2% |
| Volatility target | target 9.0% | 2.2% | 0.0% | 8.8% | -10.1% | 13 of 455 | 8.6% |
| Volatility target | target 10.0% | 2.7% | 0.0% | 9.2% | -11.1% | 15 of 455 | 9.0% |
| Volatility target | target 11.0% | 3.3% | 0.1% | 9.5% | -11.9% | 18 of 455 | 9.3% |
| Volatility target | target 12.0% | 3.6% | 0.1% | 9.8% | -12.7% | 21 of 455 | 9.7% |
| Volatility target | target 13.0% | 4.1% | 0.2% | 10.0% | -13.3% | 24 of 455 | 9.9% |
| Volatility target | target 14.0% | 4.3% | 0.3% | 10.1% | -13.9% | 24 of 455 | 10.1% |
| Volatility target | target 15.0% | 4.6% | 0.4% | 10.3% | -14.3% | 25 of 455 | 10.3% |

</details>
