# Engine, Phase A: the walk-forward scoreboard

Re-runs portfolio methods at every past decision date, using only the data
available on that date, and scores the stitched-together record against simple
baselines. It also puts the old tool's saved outputs on the same board. It is
deterministic and uses no LLM. It is the acceptance test that any later
change, including Phase B's dynamic strategies and any LLM-proposed idea, has
to pass.

```bash
python -m universe fetch && python -m universe history   # fund lists, year-ends since 2007 (once)
python -m engine fetch                                    # 16 long-history stand-ins, one Yahoo request
python -m engine board                                    # -> engine/output/board.{md,json}, ~15 s
```

Run these from the repo root with the project venv. `board` appends every
method configuration it scores to `engine/output/trials.jsonl`; use
`--no-log` for scratch runs. Tests: `pytest tests/test_engine.py` (20 tests,
no network).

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

### 3. At a 5% or 10% limit, nothing qualified since 2008

On the recent board, no method breached at most once in 20 years and also
beat the matched baseline. The matched baseline itself earned 2.5% a year at
5% and 3.5% at 10%, with one breach (2008). This is the gap Phase B's dynamic
rules target. In the review's in-sample test they added 1–4 points a year at
the same calendar-year limit, but they still have to show it here, out of
sample.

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
| `walkforward.py` | Calls `decide()` at each decision date (each December, or each month-end) and holds the weights. Rebalances monthly, charging 5 bp per unit traded. Missing data raises an error instead of counting as a zero return |
| `methods.py` | Baselines (T-bills, 60/40, 40/60, inverse-volatility, equal weight, matched stocks + T-bills), the naive optimizer (4 variants), and the saved outputs as reference rows |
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
- **Long board is baselines only.** It has no candidate methods yet. Phase B
  adds rules (annual-reset floor, trend, volatility targeting) that can run
  from 1990.
