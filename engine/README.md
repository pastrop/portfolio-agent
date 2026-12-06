# Engine: the walk-forward scoreboard (Phase A), dynamic rules and the menu (Phase B)

Re-runs portfolio methods at every past decision date, using only the data
available on that date, and scores the stitched-together record against simple
baselines. It also puts the old tool's saved outputs on the same board. It is
deterministic and uses no LLM. It is the acceptance test that any later
change, including Phase B's dynamic strategies and any LLM-proposed idea, has
to pass.

```bash
uv run python -m universe fetch     # fund data from Yahoo (once; ~10 min the first time)
uv run python -m universe history   # fund lists at each year-end since 2007 (once)
uv run python -m engine fetch       # 16 long-history stand-ins, one Yahoo request
uv run python -m engine board       # -> engine/output/board.{md,json}, ~30 s
uv run python -m engine menu        # -> engine/output/menu.{md,json}, ~6 s
```

Run these from the repo root with the project venv. `board` appends every
method configuration it scores to `engine/output/trials.jsonl`; use
`--no-log` for scratch runs. Tests: `pytest tests/test_engine.py` (32 tests,
no network).

## Phase B results: dynamic rules (data through October 2026)

Phase B adds three rules that hold US stocks and T-bills and change the stock
share every month-end (`rules.py`), and a menu that states each loss limit as
a chance (`menu.py`). They are not combined with the optimizer yet.

- **Floor rule (CPPI).** Stock share = multiplier × (value − floor) ÷ value,
  between 0 and 100%. For a calendar-year limit the floor is (1 − limit) × the
  value on 31 December, so it resets each January. For an any-12-months limit
  it is (1 − limit) × the highest month-end value of the last 12 months. It
  breaks only if stocks fall more than 1/multiplier within one month.
- **Trend filter.** A set stock share while the stock index is above its
  average of the last 10 month-ends, otherwise all T-bills.
- **Volatility target.** Stock share = target ÷ volatility of the last 6
  monthly stock returns, at most 100%.

Each rule appears on the board *at the limit*: its setting (multiplier, share
or target) is refitted each December like the matched baseline's, as the
largest setting whose worst loss on all history up to then stayed within the
limit. The floor rule also appears with a fixed multiplier of 5, the setting
the review tested.

### 6. The floor rule beats the matched baseline at every limit

Calendar-year limit, out of sample:

| Limit | Board | Matched baseline | Floor rule, multiplier 5 | Floor rule at the limit | Trend at the limit | Volatility target at the limit |
|---|---|--:|--:|--:|--:|--:|
| 5% | 1990–2026 | 5.4%, 4 of 36 (worst −11.9%) | **5.8%, 0 of 36** (−4.9%) | 6.6%, 1 of 36 (−5.6%) | 5.9%, 2 of 36 (−14.2%) | 6.4%, 3 of 36 (−15.0%) |
| 5% | 2008–2026 | 2.5%, 1 of 18 (−10.1%) | **4.7%, 0 of 18** (−4.9%) | 4.5%, 1 of 18 (−5.6%) | 4.9%, 1 of 18 (−11.0%) | 3.3%, 1 of 18 (−7.5%) |
| 10% | 1990–2026 | 6.2%, 3 of 36 (−19.2%) | **8.1%, 0 of 36** (−9.8%) | 9.4%, 1 of 36 (−10.5%) | 7.4%, 2 of 36 (−15.7%) | 6.8%, 3 of 36 (−20.9%) |
| 10% | 2008–2026 | 3.5%, 1 of 18 (−18.9%) | **7.5%, 0 of 18** (−9.8%) | 8.0%, 1 of 18 (−10.5%) | 6.4%, 1 of 18 (−15.7%) | 4.4%, 1 of 18 (−13.6%) |
| 15% | 1990–2026 | 7.0%, 2 of 36 (−26.6%) | **9.7%, 0 of 36** (−14.7%) | 10.1%, 1 of 36 (−15.5%) | 9.0%, 1 of 36 (−20.4%) | 7.6%, 2 of 36 (−21.6%) |
| 15% | 2008–2026 | 4.5%, 1 of 18 (−26.6%) | **9.5%, 0 of 18** (−14.7%) | 9.6%, 1 of 18 (−15.5%) | 8.0%, 1 of 18 (−20.4%) | 5.5%, 1 of 18 (−19.4%) |

Each cell: return a year, years past the limit, and (worst year).

- **The floor rule with multiplier 5 never broke a limit**, on either board
  or definition. Since 2008 it earned 2–5 points a year more than the
  matched baseline. Its worst years were all 2008, just inside the limit
  (−4.9%, −9.8%, −14.7%), because October 2008 (−16.5% for the S&P 500)
  came close to the 20% one-month fall that breaks a multiplier of 5.
- **Caveat: multiplier 5 was not chosen blind.** The review picked it in a
  study of 1985–2025, the same history. The out-of-sample version is
  *at the limit*. Going into 2008 it had fitted a multiplier of 10, the top
  of the range it tries: in its history (1980–2007) the worst month, October
  1987, came after a strong rise had built a large cushion, so even 10
  passed. It lost 0.5–0.6 points more than the limit in 2008 (−5.6% against
  5%). Today's fitted multipliers are 4.75–5.5, because 2008 is now in the
  history. That single small breach makes it ineligible on the 18-year board,
  where one breach is already more than 1 in 20.
- **Breach counts hide size.** The fitted floor rule's one breach was 0.6
  points past the limit. The matched baseline's breaches at 5% went to
  −11.9%, and the trend rule's to −14.2%.
- **Trend and volatility targeting did not hold up.** The trend rule fitted
  its share on calm years and then met a fast fall: 1990 at 5%, 2022 at 10%
  and 15%. Volatility targeting reacts to a fall only after it shows up in
  the last 6 months of returns, too late for 2002 and 2008. On the
  any-12-months boards several of them are eligible. That is because a
  breach rate over 431 overlapping windows tolerates far more bad months
  than 1 in 20 independent years.
- **Cost: trading.** The rules trade 1–3 times the portfolio a year (60/40:
  0.2). At 5 bp per unit traded that is already charged. In a taxable
  account the realised gains would cost more.

### 7. The menu: the limit as a chance

`python -m engine menu` runs every rule at a range of settings over 20,000
made-up years. Each is built from random 6-month stretches of 1987–2026
history, using the what-if tool's method and settings (see `menu.py`). For
each chance you accept of a year past the limit, it shows the option with
the highest typical return. Calendar-year limit, summarised from
[output/menu.md](output/menu.md):

| Accepted chance of a year past 5% | Best option | Typical return/yr | Actual years past 5%, 1988–2025 |
|--:|---|--:|--:|
| up to 0.5% | Floor rule, multiplier 4.75 (the board's fitted setting today) | 5.8% | 0 of 38 |
| up to 1% | Floor rule, multiplier 5 | 6.0% | 0 of 38 |
| up to 3% | Floor rule, multiplier 6 | 6.5% | 1 of 38 |
| up to 5% | 40/60 stocks/bonds | 7.7% | 2 of 38 |
| up to 7.5% | 60/40 stocks/bonds | 8.9% | 3 of 38 |

At 10% and 15% the floor rule is the best option up to a 3–5% chance. Read
the menu with three cautions:
- **The chances are too low for slow slides.** Joining random 6-month
  stretches breaks up 2000–02 and 2008. That is why each row also shows the
  rule's actual record over the real years. For 75% stocks + T-bills at 5%
  the menu says 9.8% and history says 5 of 38 (13%).
- **The trend rule is at a disadvantage in made-up years.** Its 10-month
  signal is computed across stretches that were not next to each other in
  history.
- **1987–2026 was a good period for bonds** (falling rates until 2021), which
  flatters the stock/bond mixes.

## Results (data through October 2026)

The full board, with every method, both loss definitions and the data checks,
is in [output/board.md](output/board.md). Two boards, because history runs out
at different dates:

- **Recent, 2008–2026:** everything, including methods that use the
  pipeline's fund lists (the first is as of December 2007) and the saved
  outputs.
- **Long, 1990–2026:** methods that need only US stocks, bonds and T-bills.

### 1. Fitting weights to the past fails out of sample, at every limit

The naive optimizer re-optimises each December. It maximises past growth,
subject to its worst past calendar year staying within the limit. At every
single decision, its in-sample worst year was within the limit.

| Limit (calendar year) | Fund list, history | Promised/yr | Delivered/yr | Years past limit | Worst year |
|---|---|--:|--:|--:|--:|
| 5% | core, 10y | 10.5% | 5.6% | 3 of 18 (2008, 2013, 2022) | −28.2% (2008) |
| 5% | core, 5y | 13.5% | 4.9% | 4 of 18 | −36.6% (2008) |
| 5% | core + extended, 10y | 12.0% | 6.3% | 3 of 18 | −28.2% (2008) |
| 15% | core, 10y | 11.1% | 4.6% | 3 of 18 | −32.6% (2008) |
| 15% | core + extended, 10y | 12.9% | 6.6% | 3 of 18 | −32.6% (2008) |

Going into 2008, at a 5% limit, it held 40% emerging markets, 27% long
Treasuries, 22% REITs and 11% developed ex-US, with no cash. Gold and TIPS
were left out because they lacked 10 years of history. Over 1998–2007 that
mix grew 11.9% a year, and its worst calendar year was −4.7%. In 2008 it lost
28.2%.

Its latest answer for a 5% limit is 39% US stocks, 39% gold and 17%
commodities, with almost no cash. That mix never lost more than 5% in a
calendar year over 2016–2025. The old tool chooses weights the same way, from
remembered history, so it inherits this failure mode.

### 2. Simple mixes are hard to beat

- **40/60 stocks/bonds** is eligible at a 15% limit on both boards. It
  returned 7.4% a year since 1990 and 6.3% since 2008, with no calendar year
  past −15%. The worst year was 2022, at −14.8%.
- **Inverse-volatility "risk parity", stocks/bonds** is eligible at 5% and
  10% on the long board: 6.4% a year with one year past the limit (2022,
  −13.8%).
- **The matched baseline** is stocks plus T-bills, with the stock share set
  each December so the worst loss so far stays within the limit. At 5% it
  broke the limit 4 times since 1990 (2000, 2001, 2002, 2008). Each crisis
  was worse than any before it.

### 3. At a 5% or 10% limit, no Phase A method qualified since 2008

On the recent board, no method breached at most once in 20 years and also
beat the matched baseline. The matched baseline itself earned 2.5% a year at
5% and 3.5% at 10%, with one breach (2008). This is the gap Phase B's dynamic
rules target; see result 6.

### 4. The old tool's saved outputs (picked with hindsight)

These portfolios were chosen in 2026 by a model that knew how 2008–2025 went,
so this record flatters them.

| Cap | Saved output | Claimed return | Claimed max drawdown | Delivered/yr since 2008 | Worst year | Years past cap |
|---|---|--:|--:|--:|--:|--:|
| 5% | Jun 3 | 6.1% | 4.5% | 4.3% | −4.7% (2008) | 0 of 18 |
| 5% | Jun 6 | – | – | 6.4% | −19.3% (2008) | 2 of 18 |
| 5% | Jun 7 | – | – | 5.7% | −12.8% (2008) | 2 of 18 |
| 5% | Jun 9 | 5.0% | 4.6% | 5.0% | −5.2% (2008) | 1 of 18 |
| 5% | Jun 13 | 5.7% | 4.7% | 6.0% | −16.8% (2008) | 2 of 18 |
| 15% | Aug 14 final | 6.8% | 14.2% | 6.3% | −22.1% (2008) | 1 of 18 |
| 15% | Aug 14 refined (rejected by the tool) | 5.4% | 14.2% | 6.5% | −14.5% (2008) | 0 of 18 |

- Even with hindsight, three of the five 5%-cap portfolios lost 13–19% in
  2008.
- The one that stayed within its cap (Jun 3) holds 33% T-bills, 13% gold and
  13% managed futures. Those are the assets known today to have held up in
  2008 and 2022.
- At 15%, the version the tool rejected was the one that kept to the cap.
- Live since they were made: +0.2% to +2.0% over 4 months for the June
  outputs, and −1.8% to −1.9% over 2 months for August. That is too short to
  judge.

### 5. History can't confirm a 1-in-20 limit

Eighteen years allow zero breaches at a 1-in-20 tolerance, so a single bad
year decides the verdict. One breach in 18 years is consistent with a true
yearly chance anywhere from 1% to 21% (90% interval). One breach in 36 years
is consistent with about 1% to 12%. The board's eligibility verdicts are therefore
point estimates, and the headline shows each interval. Phase B's probability
estimate (item 4 of the review) is the fix: resampled scenarios, reported as
a chance with its uncertainty.

Breach counts also say how often a limit broke, not by how much. The risk
parity mix that is eligible at 5% lost 13.8% in its one breach year. And
calendar years hide slow slides: the matched baseline at a 15% limit stayed
inside it in 2000 and 2001, yet fell 44.7% from peak to trough by 2002.

## How it works

| Module | Role |
|---|---|
| `data.py` | Monthly returns per *exposure key*. A core asset class uses the pipeline's near-copy chain at the decision date, oldest fund first, extended back with a stand-in. `cash` is SGOV, then BIL, then the 13-week T-bill yield. Extended/granular entries use their ETF chain only. `ref:TICKER` keys hold the saved outputs |
| `view.py` | What a method sees at a decision date. Everything is cut off at that date. Asking for later data raises `LookAheadError`, so peeking crashes instead of quietly helping |
| `loss.py` | Two explicit definitions: calendar year, and every 12-month window. A window with a missing month is counted as *unverifiable* and reported, never dropped |
| `walkforward.py` | Calls `decide()` at each decision date (each December, or each month-end) and holds the weights. Rebalances monthly, charging 5 bp per unit traded. Missing data raises an error instead of counting as a zero return. Methods also see their own past returns (the floor rule needs its value) |
| `methods.py` | Baselines (T-bills, 60/40, 40/60, inverse-volatility, equal weight, matched stocks + T-bills), the naive optimizer (4 variants), the dynamic rules (`Dynamic`), and the saved outputs as reference rows |
| `rules.py` | The floor, trend and volatility-target rules: one month-by-month simulator used by both the walk-forward methods and the menu (tested to give identical records), and the December refit |
| `menu.py` | Block bootstrap over the engine's monthly data (6-month blocks, 20,000 paths, seed 7, as in the what-if tool's `risk.py`, which is unchanged) and the menu by accepted chance |
| `scoreboard.py` | Scores every method on both boards for limits of 5/10/15% under both definitions. Assigns verdicts and appends to the trial log |

**Verdict.** A method is *eligible* if two things hold. Its breach rate must
be within the tolerance (1 in 20 by default). And it must beat the matched
baseline's return with no more breaches. Reference rows are never eligible.

**Honesty rules.**
- **Point-in-time parameters.** Methods estimate parameters from the view at
  each decision; nothing is tuned on the future.
- **Fixed asset list.** It comes from the pipeline's point-in-time lists,
  with and without managed futures.
- **Every variant counted.** Each configuration scored is in the trial log.
  The board shows how many there were, so a best-of-many winner can be
  discounted.
- **Reproducible runs.** Each run records a data snapshot hash and code
  version. The same inputs give the same record (tested).

### Where the long history comes from

Before an asset class had an ETF, its history comes from a long-running
stand-in fund. Each stand-in was compared with the ETF whose history it
extends (the oldest ETF in that class), using monthly returns over the months
both existed. A correlation of 1.0 means they moved identically. Tracking
error is the typical yearly gap between their returns.

| Exposure | ETF | Stand-in (data from) | Months compared | Correlation | Tracking error/yr |
|---|---|---|---|--:|--:|
| US stocks | SPY | VFINX (1980) | 1993–2026 (405) | 0.998 | 0.8% |
| US aggregate bonds | AGG | VBMFX (1987) | 2003–2026 (277) | 0.978 | 0.9% |
| Long Treasuries | TLT | VUSTX (1986) | 2002–2026 (291) | 0.992 | 2.3% |
| TIPS | TIP | VIPSX (2000) | 2004–2026 (274) | 0.993 | 0.7% |
| Developed ex-US stocks | EFA | VGTSX (1996) | 2001–2026 (302) | 0.984 | 3.0% |
| Emerging stocks | EEM | VEIEX (1994) | 2003–2026 (282) | 0.978 | 4.4% |
| REITs | IYR | VGSIX (1996) | 2000–2026 (316) | 0.995 | 2.2% |
| Gold | GLD | COMEX gold futures (2000) | 2004–2026 (263) | 0.992 | 2.2% |
| High yield | HYG | VWEHX (1980) | 2007–2026 (234) | 0.906 | 4.4% |
| Commodities | DBC | PCRIX (2002) | 2006–2026 (248) | 0.906 | 8.2% |
| Managed futures | DBMF | RYMFX (2007) | 2019–2026 (89) | **0.701** | **8.0%** |

The same check for every class, including intermediate and short Treasuries
and investment-grade credit, is in the Data section of
[output/board.md](output/board.md).

Managed-futures history before mid-2019 is a weak proxy. While both existed,
RYMFX also earned about 4% a year less than DBMF. Funds in that category
differ from each other (DBMF vs KMLM vs AQMIX: 0.55–0.61), so treat any result
that leans on 2008-era managed futures with care.

## Fixed while building this

- **History chains in the pipeline** (`universe/build.py`) now run oldest
  fund first. Today's S&P 500 pick, SPYM, was SPLG until recently and
  followed a different large-cap index until 2017: its tracking error to SPY
  was 2–5% a year through 2016, against 0.1–0.3% since 2020. Putting the
  representative first had spliced that other index into the S&P 500 series.
  The fund lists are unchanged. In the sanity check in `universe/README.md`,
  returns moved by 0.1–0.4 points and worst years by up to 1 point; the
  conclusion holds.
- **The optimizer** could start a random restart above its 40% per-asset cap
  (it renormalised after clipping) and stay there. Fixed here. The review's
  copy (`review/evidence/optimizer.py`) is left as run, because its numbers
  are the ones the review quotes.
- **The pipeline's history** now starts at the end of 2007, so list-based
  methods face 2008.

## Known limits

- **One historical path.** Eighteen to thirty-six years is a small sample
  (see result 5).
- **Survivorship and fees.** Funds and stand-ins are today's survivors.
  Before 2007, T-bills come from the yield with no fund fee. Stand-in mutual
  funds carry their own (higher) fees.
- **No taxes; overlays as cash.** Option overlays in the saved outputs count
  as cash, with no hedge credit.
- **Untracked ETF switches.** Switching the ETF that represents a class
  between years isn't charged as turnover (a few bp).
- **Monthly checks.** The rules act at month-ends. A fall of more than
  1/multiplier inside one month breaks the floor (October 1987 was −21.7%).
  Daily data would narrow this, at more trading.
- **The rules hold only US stocks and T-bills.** Using the optimizer's mix
  in place of US stocks is not built yet. The multiplier would then have to
  match that mix's worst month.
