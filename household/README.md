# Household check (phase H1)

The household check measures all of your accounts as one portfolio: taxable,
traditional (IRA, 401(k), 403(b)), Roth and HSA. Each account can hold stocks,
ETFs, mutual funds, target-date funds, money-market funds, 401(k) funds with
no public ticker, and uninvested cash. It proposes no trades. The planner that
proposes trades is phase H2 (see `review/HOUSEHOLD_PLAN.md`).

A person with a spreadsheet can add up account balances. The check does the
parts that take a lot of lookups or arithmetic by hand:

- **"Your money" view.** A traditional account counts at 71% by default,
  because 29% goes to tax when the money comes out. Every percentage is shown
  on both the broker's numbers and on your money.
- **Companies counted through funds.** One stock's total is the shares you
  hold directly plus its weight inside every stock fund you hold, in every
  account.
- **Losses in 2008, 2020 and 2022.** Each holding's own calendar-year return
  is weighted by your money. A single stock uses its own loss (AAPL fell
  56.9% in 2008), not its index's. Any holding without 2008 data gets a
  long-history stand-in.
- **What-if's checks on the whole household.** These are the daily-data
  stress years, the simulation and the correlations, run unchanged.
- **Tax and returns.** It shows the yearly tax on dividends and interest in
  taxable accounts, and each holding's return after tax and after inflation.
- **Warnings.** These cover the wash-sale rule (same ticker only in H1),
  purchases less than a year old, and companies above 10% of your money.

There are no LLM calls and no API cost. Yahoo requests contain only ticker
symbols.

## Run it

```bash
uv run python -m household template                              # writes household/private/household.json
uv run python -m household import lots.csv --account Brokerage   # purchases from a broker CSV
uv run python -m household check household/private/household.json
```

The report goes next to the input file as `household_check.md` and
`household_check.json`. Use `--out DIR` to put it somewhere else. Both the
`household/private/` folder and every `household_check*` file are
git-ignored.

Options for `check`:
- `--limit 0.15` sets the loss limit;
- `--no-whatif` skips what-if's daily-data checks;
- `--refresh` ignores the Yahoo cache in `household/.cache/` (prices are kept
  1 day and fund data 7 days).

Options for `import`:
- `--account NAME` names the account, which is created if it isn't in the
  file; `--type` sets its type (default `taxable`);
- `--into PATH` is the household file (default `household/private/household.json`);
- `--cost-per-share` says the cost column is the price per share, not the total.

For each symbol in the CSV, `import` replaces the holding's purchases and sets
its share count to their total. When the count changes it prints the old one,
for example `VTI: 1 purchase, 60.0000 shares, cost $8,880.00 (was 100.0000
shares; check that the CSV lists every purchase)`. Lines it can't use are
skipped, and each gets a note with the reason: a date such as `Various`, 0
shares, or a cost that is missing or negative. The file is written to a
temporary file first and then swapped in, so a failed import leaves it as it
was.

The first run on an 8-holding file took about 10 seconds, what-if's checks
included.

## The input file

The file is one JSON document. `python -m household template` writes a filled-in
example. Rates are fractions, so 15% is `0.15`. Keys that start with `_` are
comments.

| Part | Keys |
|---|---|
| `settings` | `limit`, `federal_income` (0.24), `federal_gains` (0.15), `state` (0.05), `surtax` (false), `withdrawal_tax` (federal income + state), `inflation` (0.025), `expected_returns`, `company_warning` (0.10), `unrealised_gains_tax` (false) |
| account | `name`, `type` (`taxable`, `traditional`, `roth`, `hsa`; `ira`, `401k`, `joint` and similar are accepted), `holdings`, `menu`, `contributions`, `reinvest_dividends`, `recent_buys` |
| holding | `symbol`; `shares` or `lots` or `value`; optional `price`, `proxy`, `yield`, `cap_gain_payout`, `state_tax_free` |
| lot (purchase) | `date`, `shares`, `cost` (total dollars). Needed in taxable accounts only. |
| `keep` | `account`, `symbol`, `at_least`. Read now; used by the H2 planner. |

Special cases:
- **A 401(k) fund with no public ticker:** give `value` (or `shares` and
  `price`) and a similar public fund as `proxy`. The proxy supplies its
  history, class and yield.
- **Uninvested cash:** use symbol `CASH` with a `value`.
- **A broker on average cost:** for a mutual fund, enter one lot at the
  average cost.

The check stops and lists every problem at once when:
- a holding's purchases don't add up to its share count;
- a date is in the future;
- an account type is unknown;
- a rate looks like a percent (`15` instead of `0.15`).

It warns, and carries on, about:
- unknown keys, such as `share` instead of `shares`;
- purchases listed in tax-free accounts, which are ignored;
- taxable holdings without purchases.

## Results: the plan's made-up household

This is the household from section 3 of `review/HOUSEHOLD_PLAN.md`. Its file
is `household/examples/example_household.json`. Prices are pinned so the
values match the plan; everything else came from Yahoo on 2026-12-05.

**Your money:** $869,500 of $1,000,000. The 401(k)'s $450,000 counts as
$319,500.

| | Broker's numbers | Your money |
|---|---:|---:|
| Stocks | 80.0% | 80.3% |
| Bonds | 15.0% | 13.9% |
| Cash | 5.0% | 5.8% |

**Largest company: AAPL, 16.5% of your money ($143,890).** It is made up of:
- $100,000 held directly;
- $11,550 through VOO;
- $19,134 through the 401(k)'s VFIAX;
- $13,206 through QQQ.

Held directly, it is 10.0% of the broker total. MSFT is 9.5% of your money.

**Losses**, judged against the 15% limit:

| Year | Yearly check, your money | Yearly check, broker's numbers | What-if's daily check |
|---|---:|---:|---:|
| 2008 | −32.2% | −31.6% | −32.6% |
| 2020 | +29.8% | +28.0% | +28.0% |
| 2022 | −20.4% | −19.9% | −20.6% |

The household is outside the limit in 2008 and 2022. In 2008 the taxable
account alone lost an amount equal to 14.9% of the household's money.

The two checks differ by up to 1.8 points, for three reasons:
- **Rebalancing.** The yearly check holds each position through the year.
  What-if's backtest rebalances to the starting weights every day.
- **Stand-ins.** What-if's own fixed list replaces BND with AGG.
- **Start date.** What-if's year starts at the first close of January, so it
  misses the first day's return.

**Simulation** (what-if, sample 2007–2026). It estimates where a lump sum
ends up after 1 year:
- median +15%;
- 14% chance of ending down;
- 1-in-20 outcome −15%;
- 1-in-100 outcome −29%.

**Yearly tax** in the taxable account is $1,572:

| Holding | Yearly tax | Rate |
|---|---:|---|
| BND | $600 | 29% |
| VUSXX | $493 | 24%, Treasury interest, no state tax |
| AAPL, MSFT and VOO together | $479 | 20% |

The two interest-paying holdings are 25% of the account's value but cause 70%
of its tax. The tests reproduce the plan's $1,571 from the plan's fixed
yields; Yahoo's yields on the day of this run add $1.

**After tax and inflation**, compared between account types:

| | In the taxable account | In the 401(k) or Roth |
|---|---:|---:|
| VUSXX | +0.62% | +1.60% |
| BND | +0.44% | +1.64% |

**Stand-ins used:**
- SPY for VOO in 2008. VOO started in 2010; SPY is the oldest fund in VOO's
  near-copy group in the fund list.
- SHV for VUSXX in every year. A money-market fund keeps a $1 price, so its
  price history shows no return.

## Results: every kind of holding

A second made-up household (17 holdings in four accounts, not committed) was
run on live Yahoo data to check recognition:

| Holding | Recognised as | History used |
|---|---|---|
| META | US stock, Communication Services | VOX for 2008 (listed 2012), with a warning that a sector fund falls less than one stock |
| GOOG | US stock; GOOG and GOOGL counted as one company (Alphabet) | own |
| ORCL | US stock; short-term purchase at a loss flagged | own |
| ASML | international stock (Netherlands): 70% of dividends qualified | own. Its weight in QQQM is outside Yahoo's top 10, so it was estimated from company size: 1.5% |
| VTEB | muni bond ETF, taxed at 5% (state only); dividends reinvested while it is below cost, so the wash-sale warning fired | VWITX for 2008 |
| VXUS | international stock ETF | EFA for 2008 |
| FCNTX | mutual fund. Yahoo gives no category, so it is split by Yahoo's own percentages (97% US stocks). It is an active fund, so 2.9% a year of capital-gain payouts | own |
| VMFXX | money-market fund, interest taxed at 29% | SHV, every year |
| CASH | uninvested cash, 0.5% ballpark yield | SHV, every year |
| VTTSX | target-date fund: 54% US stocks, 36% international, 8% bonds, 2% cash | a blend of SPY, EFA, AGG and SHV in those shares, for 2008 |
| VFORX | target-date fund: 44% / 29% / 25% / 2% | own |
| VGIT | Treasury bond ETF, 24% (no state tax) | IEF for 2008 |
| VNQ | real estate ETF; dividends taxed as ordinary income | own |
| GLD | gold | own |
| DBMF | managed futures, counted as Other | none. It is left out of 2008 (97% of your money covered), and what-if's simulation starts in 2019. |
| STABLE VALUE | 401(k) fund with no ticker, described by its proxy SHV | SHV, every year |
| QQQM | US stock ETF | QQQ for 2008 and 2020 (listed October 2020) |

## How the numbers are computed

**Your money.** This is each holding's value times its account's factor:
- taxable, Roth and HSA: 1.0;
- traditional: 1 − the withdrawal tax.

With `unrealised_gains_tax` on, the tax on selling every taxable purchase is
also taken off. Gains and losses net across the household, and a net loss
counts only for the $3,000 a year that can reduce other income.

**Yearly loss check.** For each holding:
1. Take its return from the last close of the previous year to the last
   close of the year.
2. Weight the returns by your money.

Holdings without data are left out and the rest are scaled up. A year with
less than 90% of your money covered is not judged. This is the same rule as
what-if's.

**Which history stands in.** The first rule that applies:
1. Your `proxy`. It is used in every year.
2. Money-market funds and cash: SHV, in every year.
3. Otherwise the holding's own data, for every year it covers.

For years before its data starts, the stand-in is the first of these that has
2008 data:
1. what-if's fixed list (`risk.RISK_PROXY_MAP`);
2. the oldest fund in its near-copy group in the fund list (`universe/output`);
3. what-if's category table;
4. for a stock, its sector fund;
5. for a target-date fund, a blend of index funds in its split;
6. a fund for its asset class.

If none has data, the holding is left out of 2008, with a warning.
What-if's checks get the same stand-ins through `evaluate()`'s `model_alloc`.

**Companies.** A company's total is:
- the shares you hold directly;
- plus, for each stock fund you hold, its weight in Yahoo's top-10 list times
  your money in that fund.

When a stock you hold directly is outside a fund's top 10, its weight is
estimated from the smallest company in the top 10 whose market value Yahoo
gives: that company's weight × (your stock's market value ÷ that company's
market value), and never more than that company's weight. The estimate is only made in:
- S&P 500 and total-market funds (Morningstar "Large Blend");
- Nasdaq-100 funds, for NASDAQ-listed stocks.

Target-date funds hold other funds, so the companies inside them are not
counted.

**Tax.** Yearly tax on a taxable holding is value × yield × the rate for its
kind of income. Mutual-fund capital-gain payouts are added at the long-term
rate.

| Kind of income | Rate with the defaults |
|---|---|
| Qualified dividends | 20% |
| Interest | 29% |
| US Treasury interest | 24% |
| Muni interest | 5% |
| Foreign dividends | 70% counted as qualified |
| Payouts of option-income funds such as JEPI and JEPQ | 29%, as ordinary income |

Option-income funds are those in Yahoo's categories Derivative Income, Option
Writing and Options Trading. Most of what they pay comes from selling options,
which is taxed as ordinary income. Some of these funds pay part as return of
capital or capital gains, which is taxed less, so 29% is the high end.

Capital-gain payouts are ballpark: 0.3% a year for index mutual funds, 3% for
active stock mutual funds, 0% for ETFs.

**After tax and inflation.**
- Stocks are assumed to return 7%; bonds and cash return their current yield.
- In a taxable account, the yearly tax is taken off that return.
- In a tax-free account it isn't. In a traditional account the withdrawal tax
  is already taken off "your money".
- Inflation (2.5%) is then subtracted.

## Tests

`tests/test_household.py` has 60 tests and uses no network. Yahoo data is
replaced by fixed data: the same returns, yields and fund weights that
produced the plan's example. The tests reproduce:
- the mix: 80.0/15.0/5.0 on the broker's numbers and 80.3/13.9/5.8 on your money;
- AAPL at 16.5% and MSFT at 9.5%;
- the losses: 2008 −32.2%, 2020 +29.8%, 2022 −20.4%, and −14.9% for the taxable account alone;
- the tax: $1,571, of which BND $600 and VUSXX $492;
- VUSXX at +0.62% after inflation.

They also cover:
- recognition of each holding type;
- a stand-in for every young holding;
- tax by kind of income, including option-income funds such as JEPI;
- validation of the input file;
- the CSV import (including skipped lines, the per-share cost option,
  columns whose name only starts like a known one, such as "Cost Basis
  Method", and a failed write) and the template;
- the tax on unrealised gains, with losses netted and capped;
- the wash-sale and short-term warnings;
- the company-size estimate;
- Yahoo's yield fields.

```bash
uv run pytest -q      # 140 passed
```

## Known limits

- **Taxes are ballpark:** no brackets, state rules or alternative minimum tax.
  Some states tax Treasury funds that hold less than 50% Treasuries.
- **Wash sales (H1):** only the same ticker, or the same company, is checked.
  Share classes of one fund (BND and VBTLX) and funds on the same index
  (VOO and IVV) are phase H3.
- **Three past years:** the loss check says nothing about a different kind of
  crash.
- **Stand-ins can understate losses:** a sector fund falls less than a single
  stock.
- **Overlap is partly estimated:** it uses Yahoo's top-10 lists. When a fund's
  list shows only one of Alphabet's two share classes, the other class is
  missed.
- **Yields:** stocks use the coming year's dividend over the price; funds use
  Yahoo's figure. If Yahoo has none, the yield is a ballpark: 1.2% for US
  stocks, 4.2% for bonds, 0.5% for uninvested cash.
- **Not tax advice.**
