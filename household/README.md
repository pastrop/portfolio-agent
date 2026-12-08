# Household check and planner (phases H1 and H2)

The household check measures all of your accounts as one portfolio: taxable,
traditional (IRA, 401(k), 403(b)), Roth and HSA. Each account can hold stocks,
ETFs, mutual funds, target-date funds, money-market funds, 401(k) funds with
no public ticker, and uninvested cash. The check proposes no trades; the
planner (below) does. The plan for both is `review/HOUSEHOLD_PLAN.md`.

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
uv run python -m household plan household/private/household.json  # suggested trades
```

The report goes next to the input file as `household_check.md` and
`household_check.json`. Use `--out DIR` to put it somewhere else. Both the
`household/private/` folder and every `household_check*` file are
git-ignored.

Options for `check`:
- `--limit 15` sets the loss limit (15, 15% and 0.15 all mean 15%). If
  neither the file nor `--limit` sets one, `check` uses 10% and says so in the
  report;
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
| `settings` | `limit` (yours to set: `plan` asks for it, and Enter keeps this one), `federal_income` (0.24), `federal_gains` (0.15), `state` (0.05), `surtax` (false), `withdrawal_tax` (federal income + state), `inflation` (0.025), `expected_returns`, `company_warning` (0.10), `unrealised_gains_tax` (false), `company_cap` (none; planner only), `international_share` (planner only; `null`, the default, keeps today's share), `near_term_accounts` (planner only; `null`, the default, means every taxable account; `[]` means none), `near_term_limit` (planner only; `null`, the default, means the household's limit; `"none"` means no limit of their own; `plan` asks for it) |
| account | `name`, `type` (`taxable`, `traditional`, `roth`, `hsa`; `ira`, `401k`, `joint` and similar are accepted), `holdings`, `menu` (the funds a 401(k) can buy; without one, a 401(k), 403(b), 457 or TSP buys only the funds it holds), `contributions`, `reinvest_dividends`, `recent_buys` |
| holding | `symbol`; `shares` or `lots` or `value`; optional `price`, `proxy`, `yield`, `cap_gain_payout`, `state_tax_free` |
| lot (purchase) | `date`, `shares`, `cost` (total dollars). Needed in taxable accounts only. |
| `keep` | `account`, `symbol`, `at_least`. The planner keeps at least this much of the holding. |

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

## The planner (phase H2)

`plan` suggests trades for the whole household. For all accounts at once it
chooses what to sell (in a taxable account, which purchases) and what to buy
with the money, so that:
- the household's loss on your money in each of 2008, 2020 and 2022 stays
  within the limit you set;
- the loss on the money you may need soon (every taxable account, unless the
  file lists others) stays within a limit of its own: the household's, unless
  you set another;
- international stocks stay near their share of your stocks today, give or
  take 5 points, unless you set `international_share`;
- every sale is worth at least $1,000 over 10 years after its tax, moving
  cash included; otherwise the holding stays as it is;
- the tax due now is as small as possible and the expected growth over 10
  years as large as possible.

By hand this means trying combinations; the plan document's example tried
every split in $5,000 steps. The planner weighs all of them exactly with
scipy's solver, then checks its answer with what-if's daily data and solves
again if that check fails.

```bash
uv run python -m household plan household/private/household.json
uv run python -m household plan household/private/household.json --tax-budget 5000
```

Before it plans, `plan` shows the plan at several loss limits and asks for
yours (see "The loss limit is your choice" below). Then it does the same for
the money you may need soon (see "The money you may need soon").

The report goes next to the input file as `household_plan.md` and
`household_plan.json`; both are git-ignored. It has:
- each trade with a one-line reason. For a sale this is the planner's real
  reason: payouts taxed every year (an option-income fund such as JEPI grows
  about 4.7% a year after tax in a taxable account, against 6.8% for SPYM), a
  larger fall in a past bad year than the fund that replaces it (with a
  pointer to `keep` if you want to hold on to it), or the household's loss
  limit;
- what each sale is worth: the expected gain it adds over 10 years, after the
  yearly tax, less the tax due now, compared with the best plan that keeps the
  holding; or "needed for your loss limit" (or the limit for the money you may
  need soon) when no plan that keeps it is within the limit. When keeping it
  would mean selling another holding instead, the report names that holding:
  the other sale counts $1,000 too, so such a sale can be worth less than
  $1,000 and still be made;
- when the plan moves cash into stocks, why: stocks are assumed to return 7%
  a year against what the cash fund pays now (4.10% for VUSXX in December
  2026), the loss limit sets how much, and the share in stocks if stocks
  returned 5% instead;
- the expected gain a year on your money, before and after;
- the plan again at loss limits of 5%, 10%, 15% and 20% (and yours): stocks,
  the loss in the worst past year in percent and dollars, the expected gain a
  year and the tax due now;
- the losses of the money you may need soon on its own, and of your other
  accounts, before and after; and the plan again at other limits for that
  money (1% to 5% in 1% steps, the household's limit, yours and none);
- each account before and after;
- the tax due now, and the losses and the mix before and after;
- a wash-sale calendar;
- where new contributions should go;
- the plan again with stocks returning 5% and 9% a year.

Options for `plan`:
- `--limit 15` sets the loss limit and skips the question;
- `--near-limit 10` sets the limit for the money you may need soon (`none`
  for no limit of its own) and skips that question;
- `--tax-budget 5000` caps the tax due now, in dollars. The report then also
  shows the plan with a $0 cap and with no cap, side by side;
- `--no-whatif`, `--refresh` and `--out DIR` work as for `check`.

`settings.company_cap` (for example `0.12`) adds a cap on any one company,
counted through funds the same way the check counts it.

### The loss limit is your choice

The limit is the most your money may lose in a calendar year such as 2008 or
2022. There is no right default: it trades a smaller loss in a bad year for a
smaller gain in ordinary years, and it sets how much of your money goes into
stocks. So `plan` asks for it before it plans. It first works out the plan at
limits of 5%, 10%, 15% and 20%, and at the household file's `settings.limit`
if it has one. For the made-up household below (fixed data):

```text
   Limit  Stocks  Worst year and its loss        Expected gain a year  Tax due now
      5%   20.0%  2022: -5.0% ($43,475)                       $38,149      $18,909
     10%   29.7%  2008: -10.0% ($86,950)                      $41,595       $5,957
     15%   40.2%  2008: -15.0% ($130,425)                     $45,154        -$870  <- household file
     20%   52.9%  2008: -20.0% ($173,900)                     $48,226        -$870

Your loss limit, e.g. 10 for 10% [Enter: 15% from the household file]: 12.5
Planning with a 12.5% loss limit ...
```

Enter keeps the file's limit; 10, 10% and 0.10 all mean 10%. A wrong answer
is asked again. `--limit` skips the question, and so does running `plan`
without a terminal, for example from a script; it then needs `settings.limit`
in the file. The template leaves `limit` empty.

These numbers are for calendar years, before rounding to whole shares. The
report repeats the table after planning, with each limit aimed as far below
itself as the plan had to be for what-if's daily data; your own row is the
plan itself, after rounding, with the same numbers as the report's summary.
For the same household (fixed data, $869,500 of your money):

| Loss limit | Your money in stocks | Worst past year | Loss in that year | Expected gain a year | Tax due now |
|---|---:|---:|---:|---:|---:|
| 5% | 20.0% | −5.0% (2008) | −$43,475 | $38,149 | $18,909 |
| 10% | 29.7% | −10.0% (2022) | −$86,950 | $41,595 | $5,957 |
| 15% | 40.2% | −15.0% (2008) | −$130,364 | $45,140 | −$870 |
| 20% | 52.9% | −20.0% (2008) | −$173,900 | $48,226 | −$870 |

Going from 15% to 10% gives up $3,545 of expected gain a year to lose $43,414
less in a year like 2008, and costs $5,957 of tax now because the taxable
account has to sell stocks with gains.

### The money you may need soon

The household's limit is judged on all your money together. With only that
limit, the planner puts the stocks where they cost the least tax: in the
taxable accounts. A 401(k) full of cash can then meet the household's limit
while a taxable account is all stocks. That is a problem if you may need the
taxable money in the next few years.

So the taxable accounts get a loss limit of their own, judged on their money
alone. By default it is the household's limit. `settings.near_term_accounts`
lists other accounts instead (`[]` for none), and `settings.near_term_limit`
sets another limit (`"none"` for no limit of their own). `plan` asks for it
after the household's limit. A made-up household has $100,000 of cash in a
taxable account and $400,000 in a traditional IRA (fixed data, from the
tests):

```text
Brokerage is the account whose money you may need soon (your taxable account). With only the
household's limit, the planner may put most of the stocks in it, where they often cost
the least tax. A limit of its own keeps it safer; the stocks then go to your other accounts.
The plan at a few limits for Brokerage, the household at 15% (calendar years only):

   Limit  Stocks  Worst year and its loss        Household gain a year  Tax due now  Stocks sold
      1%    9.7%  2008: -1.0% ($1,000)                         $20,352           $0           $0
      2%   12.7%  2022: -2.0% ($2,000)                         $20,395           $0           $0
      3%   15.6%  2022: -3.0% ($3,000)                         $20,435           $0           $0
      4%   18.5%  2022: -4.0% ($4,000)                         $20,476           $0           $0
      5%   21.5%  2022: -5.0% ($5,000)                         $20,516           $0           $0
     15%   49.3%  2008: -15.0% ($15,000)                       $20,882           $0           $0  <- the household's limit
    none  100.0%  2008: -36.8% ($36,800)                       $21,347           $0           $0

Most Brokerage may lose in a year like 2008, e.g. 10 for 10%, or none [Enter: 15%, the household's limit]: 10
Planning with a 15% loss limit, Brokerage 10% on its own ...
```

The table goes from 1% to 5% in 1% steps, then the household's limit, the
file's `near_term_limit` if it sets one, and none. Any number is an answer,
such as 10 here.

With no limit of its own, Brokerage would be all stocks (SPYM) and would have
lost $36,800 in 2008, while the household as a whole stayed within 15%. At
10%, Brokerage holds 36.0% in stocks and loses 10.0% in 2008 and in 2022. The
IRA holds more of the stocks: 55.2%, against 33.4% with no limit of
Brokerage's own. The household's expected gain is $20,709 a year, against
$21,343. So the answer 10 costs $634 a year of expected gain, and in a year
like 2008 Brokerage would lose about $10,000 instead of $36,800.

The report then adds:
- a summary line, "Brokerage on its own: 2008 +2.8% → −10.0%, 2020 +0.8% →
  +9.1%, 2022 +0.9% → −10.0%: within its own 10% limit in every judged year";
- "Losses by group of accounts": each group's loss on its own money;
- "Other limits for Brokerage": the table above, after planning;
- the reason on each trade the limit needs, for example "keeps Brokerage
  within its own 10% limit; its interest costs 1.22% of its value a year in
  tax here" for AGG.

If what-if's daily data shows a larger loss for the group, the planner aims
its limit lower and solves again, as for the household. If aiming lower can't
be met (a holding you keep, for example), the group's limit is held at the
last aim that could be met, while the household's is still aimed lower where
it needs to be, and the report says so.

### Results: the plan's made-up household

The example file leaves `international_share` as `null`, so the planner keeps
today's share of international stocks: none, as in the plan document's
example. It sets `near_term_accounts` to `[]`, so the household is one pool,
also as in the plan document. Without that line the taxable account would get
a 15% limit of its own, and the planner would sell all its AAPL ($17,000 of
tax) and $13,000 of MSFT ($1,560): AAPL fell 56.9% in 2008 and MSFT 44%.

**On fixed data** (the check's test data; `tests/test_planner.py`):

| Account | Trades |
|---|---|
| Brokerage (taxable) | Sell all BND: 625 shares bought in 2021, $50,000, a $6,000 loss. Buy 83 VOO ($49,800). Keep AAPL, MSFT, the 2016 VOO purchase and VUSXX. |
| 401(k) | Sell all VFIAX ($350,000). Buy $350,000 of VBTLX. |
| Roth IRA | Sell all QQQ ($150,000). Buy 1,219 SGOV ($149,937). |

| | Before | After |
|---|---:|---:|
| Your money in stocks | 80.3% | 40.2% |
| 2008 loss on your money | −32.2% | −15.0% |
| 2020 | +29.8% | +19.1% |
| 2022 | −20.4% | −13.4% |
| Yearly tax on dividends and interest | $1,571 | $1,081 |
| AAPL, counting funds | 16.5% | 13.3% |
| Expected gain a year on your money | $54,419 | $45,140 |

- **What each sale is worth**, over 10 years against the best plan that keeps
  the holding: BND $2,380, VFIAX $18,763, QQQ $20,985. A plan that keeps
  VFIAX or QQQ has to meet the limit another way, which costs more.
- **Tax due now: −$870**, a saving. The $6,000 loss reduces this year's other
  income by $3,000, which saves $870 at 29%. The other $3,000 carries forward
  to later years.
- **New money:** the 401(k)'s $2,000 a month goes to VBTLX instead of VFIAX.
- **Wash sales:** don't buy BND or AGG in any account until 2027-01-05.
- **Other stock returns:** at 5% a year instead of 7% the plan is the same. At
  9% it also sells all the AAPL ($100,000, $17,000 of tax now) and buys VOO,
  and holds 47.9% in stocks. AAPL fell 56.9% in 2008 and the S&P 500 36.8%, so
  the swap leaves room for more stocks within the limit.

**On live Yahoo data** (2026-12-06, run with `plan` itself; the file pins
prices, so the values are the same):
- **What-if's daily check was stricter.** The first answer was a hair past
  15% in 2008 after rounding to whole shares, and what-if's daily data put
  2008 at −16.4%: it rebalances every day and uses AGG's history for BND.
  So the planner aimed
  for 13.5% instead of 15% and solved again. The second answer passed both
  checks: 2008 −13.5% on the yearly numbers and −14.9% on the daily data.
- **Trades:**
  - 401(k): sell $305,052 of VFIAX, keeping $44,948; buy $112,673 of VBTLX
    and $192,379 of the money-market fund VMFXX.
  - Roth IRA: sell all QQQ; buy $149,965 of AGG.
  - Brokerage: nothing. The taxable account's $300,000 of stocks already uses
    the room for stocks under the lower target, so BND isn't swapped for VOO.
    No tax is due, and the yearly tax stays $1,572.
- **Result:** 38.2% of your money in stocks; 2008 −13.5%, 2020 +19.0%,
  2022 −13.5%. The VFIAX sale is worth $19,546 over 10 years and the QQQ sale
  $20,228.
- **Run time:** 15 seconds, what-if's checks on both answers included.

### Compared with the hand search in the plan

Section 3 of `review/HOUSEHOLD_PLAN.md` found a plan by trying every
combination in $5,000 steps: 40.7% in stocks, −14.9% in both 2008 and 2022,
and $1,081 of yearly tax. On the same fixed data the planner gets 40.2%,
−15.0% / −13.4% and $1,081. It differs in two places:
- **The Roth buys T-bills (SGOV), not a bond fund.** The hand search bought
  IUSB there. The fund list puts AGG and IUSB in BND's near-copy group, and BND
  is sold at a loss, so the planner won't buy them. T-bills held up better than
  AGG in 2022 (+0.9% against −13.0%) but gained less in 2008 (+2.8% against
  +7.9%), so the 2008 limit leaves a little less room for stocks.
- **The 401(k) buys VBTLX right away.** VBTLX and BND are two share classes of
  the same Vanguard fund. The IRS may count them as the same holding, and then
  buying VBTLX within 30 days of selling BND at a loss would cancel the loss.
  The hand search kept the 401(k)'s money in the money-market fund for 31
  days. The planner can't tell share classes apart yet (phase H3), so the
  report says "Check VBTLX in 401(k) before buying it". Until H3, you can do
  what the hand search did: buy VMFXX in the 401(k) now and switch to VBTLX
  after 2027-01-05.

### How the plan is worked out

- **What it chooses:** the dollars of each holding in each account after
  trading, and how much of each taxable purchase to sell.
- **Rules:**
  - each account's total stays the same, since money can't move between
    accounts;
  - an account with a menu buys only from it. A 401(k), 403(b), 457 or TSP
    without a menu buys only the funds it already holds, and the report asks
    for the menu: most of these plans can't buy any ETF. It is recognised by
    its type or its name; an IRA type, or a name that also says IRA or
    rollover ("Rollover from old 401k"), is an IRA;
  - any other account buys, for each kind of holding (US stocks,
    developed-market stocks, emerging-market stocks, bonds, T-bills), the
    largest fund it holds in the same Morningstar category as the fund list's
    core choice (SPYM, IDEV, IEMG, AGG or SGOV), or else the core choice
    itself. A held fund of another category is kept or sold but not bought:
    an option-income fund such as JEPI ("Derivative Income") doesn't stand in
    for an S&P 500 fund ("Large Blend");
  - no account buys individual stocks;
  - international stocks stay within 5 points of their share of your stocks
    today, or of `international_share` if you set it, counted on your money.
    Every stock fund is assumed to return the same 7%, so without this rule
    the three past years would pick between US and international funds. The
    rule gives way only where meeting it would cost more than 25 cents per
    dollar moved (for example, tax on a very large gain);
  - a sale has to be worth at least $1,000 over the 10 years: the expected
    gain it adds, after the yearly tax, less the tax due now. Otherwise the
    holding stays as it is. This includes moving cash: in the tests, $2,500
    of cash moved into stocks would add $690 over 10 years, so it stays. A
    sale that a loss limit or the company cap needs is made anyway. In the
    solver this is one yes/no choice per holding that may be sold, which
    costs $1,000 in the goal. So between two plans the one with fewer sales
    wins unless the other is worth $1,000 more for each extra sale: in the
    tests, moving $39,128 of cash into AGG is worth $670 and is made, because
    keeping the cash would mean selling a $2,500 JEPI holding instead;
  - `keep` amounts stay;
  - each year's loss on your money stays within the limit, using the same
    yearly numbers as the check; so does the loss on the money you may need
    soon, on its own money, within its own limit;
  - if set, no company above `company_cap` and no more tax now than
    `--tax-budget`;
  - a holding sold at a loss is not bought in any account. "The same holding"
    means the same ticker, the same company, or a fund in the same near-copy
    group of the fund list.
- **What it aims for:** the most expected growth of your money over 10
  years, after the yearly tax on payouts in taxable accounts, minus the tax on
  sales, minus 0.1% of every dollar traded. Stocks are assumed to return 7%;
  bonds and cash return their current yield. The 0.1% covers spreads and stops
  trades for tiny gains.
- **Which purchases it sells:** the ones with the least tax per dollar. In the
  tests it sells a $5,000 loss first, then a $3,000 long-term gain (taxed at
  20%), then part of a $3,000 short-term gain (29%). It keeps a purchase with a
  $75,000 gain.
- **Losses:** a net loss reduces other income by at most $3,000 a year; the
  rest carries forward. The planner counts the whole loss, because what
  carries forward lowers later tax. The report shows the tax due now with the
  $3,000 rule applied.
- **Smallest trade:** a purchase is at least $1,000 before rounding down to
  whole shares. A sale is at least $1,000, or 1% of the account if that is
  less, unless it sells a whole holding or purchase. Cash already in an
  account is spent on the purchases and isn't listed as a trade.
- **Rounding:** ETFs and stocks trade in whole shares. When only part of a
  purchase with a gain is sold, the shares are rounded down, so rounding never
  pushes the tax over a budget. Mutual and money-market funds trade in
  dollars. Each account buys with what it sold, and any cash left over is
  shown.
- **Checks after rounding:** the planned holdings go through the check again,
  with the yearly numbers and with what-if's daily data, for the household and
  for the money you may need soon on its own. If either is past its limit, the
  planner aims that limit lower by what was missed, plus 0.1 point, and solves
  again (at most 4 times). If aiming a limit lower can't be met, that limit is
  held at the last aim that could be met, and the other is still aimed lower.
- **When the limit can't be met** with these rules (for example, a taxable
  account alone with a tax cap), it gets as close as it can and the report
  says so.
- **Not traded:** holdings it doesn't recognise, holdings without data for all
  three years, and taxable holdings with no purchases listed, because the tax
  on selling them is unknown.

The solver is scipy's HiGHS (`scipy.optimize.milp`); one solve takes well
under a second.

## Tests

`tests/test_household.py` has 60 tests and `tests/test_planner.py` 70. Neither
uses the network. Yahoo data is replaced by fixed data: the same returns,
yields and fund weights that produced the plan's example. The check's tests
reproduce:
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

The planner's tests reproduce the example plan above: the six trades, tax due
now −$870, 40.2% in stocks, 2008 −15.0%, 2022 −13.4%, yearly tax $1,081, the
wash-sale calendar and the VBTLX flag, and the 401(k)'s contributions. They
also check:
- which purchases are sold first;
- the tax cap, including the side-by-side $0 and no-cap plans;
- the company cap (AAPL at 12% or less);
- taxable holdings with no purchases listed are not sold;
- the `plan` command;
- an option-income fund doesn't block the S&P 500 fund, and its sale gives
  the after-tax growth of both;
- international stocks stay within 5 points of the share you set (30% or
  50%), or of today's share if you don't set one: none bought when the
  household has none, and within 5 points of a held IDEV's share;
- a 401(k) without a menu buys only its own funds; an IRA without one still
  gets the core funds; 401(k), 403(b), 457 and TSP accounts are recognised by
  type or name;
- `plan` stops without a loss limit, `--limit` supplies one, and the template
  leaves it empty;
- `plan` shows the plan at each limit and asks for yours: Enter keeps the
  file's limit, a wrong answer is asked again, `--limit` skips the question,
  and no answer plans nothing; 10, 10%, 12.5% and 0.1 are read as limits;
- a sale must be worth $1,000: $2,500 of cash stays, and without the rule it
  is spent; a sale worth less is made when keeping the holding would mean
  selling another one instead, and the report names it;
- what each sale is worth in the example, and a sale the loss limit needs;
- why cash goes into stocks, shown only when the plan moves cash into stocks;
- the table of other loss limits, including a limit between its rows;
- a stock sold for its 2008 fall, and `keep` holding it;
- a wash-sale flag only for a fund in the same category (none for SPYM after
  a JEPI loss);
- the smallest purchase is a flat amount;
- cash already in an account is spent, not listed as a trade;
- the money you may need soon: by default the taxable account keeps the
  household's 15% on its own (all SPYM as one pool; SPYM and AGG with its
  own limit), "none" shows it without a limit, 5% holds it to 5%, and the
  report's group sections and tables; which accounts form the group, and
  the file's settings checked; a sale its limit needs; a limit that can't be
  aimed lower is held while the household's is still aimed lower; and `plan`'s
  second question (Enter follows the household's limit, "none", a wrong
  answer asked again, `--near-limit`, no answer plans nothing).

```bash
uv run pytest -q      # 210 passed
```

## Known limits

- **Taxes are ballpark:** no brackets, state rules or alternative minimum tax.
  Some states tax Treasury funds that hold less than 50% Treasuries.
- **Wash sales:** the check matches the same ticker or the same company; the
  planner also matches funds in one near-copy group of the fund list. Share
  classes of one fund (BND and VBTLX), and funds on the same index that the
  fund list doesn't group, are phase H3. Until then the plan report flags any
  fund in the same Morningstar category bought while a loss is taken.
- **Every stock fund is assumed to return the same:** the planner can't tell
  a better stock fund from a worse one. The US/international split stays
  near today's unless you set it; it is not a forecast.
- **Between two taxable accounts** the planner may put most of one fund in
  one account and most of another fund in the other. For tax this makes no
  difference; buy them in whichever account you like.
- **Planner returns are ballpark:** at 9% a year for stocks the example plan
  sells AAPL for $17,000 of tax; at 5% or 7% it doesn't. The report shows both
  so you can see how much the answer depends on this.
- **The money you may need soon is whole accounts:** if you may need
  $20,000 of a $100,000 taxable account, the whole account gets the limit.
  List the accounts with `near_term_accounts`, or set the limit to what the
  whole account may lose.
- **One date:** the planner plans today's trades only. It doesn't spread gains
  over several tax years.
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
