# Fund universe

Turns every US-listed ETF (~5,700) into short, nested lists of **distinct,
investable exposures** that a portfolio method can choose weights for. It is
deterministic, point-in-time and uses no LLM.

```bash
uv run python -m universe fetch     # first time ~10 min (Yahoo rate limits); cached in universe/.cache
uv run python -m universe build     # latest list  -> universe/output/universe_<date>.{json,md}
uv run python -m universe history   # the list at every year-end since 2007 -> universe/output/history.{json,md}
```

Run these from the repo root with the project venv. Once the cache exists,
`build` takes ~6 s and `history` ~10 s for all 19 dates, offline. Tests:
`pytest tests/test_universe_*.py` (48 tests, no network).

## Result (as of 2026-11-27)

| Step | Funds |
|---|--:|
| US ETFs on Yahoo's screener | 5,694 |
| with ≥$50M net assets (prices downloaded) | 3,419 |
| eligible (history, liquidity, size, cost, structure, category) | 735 |
| near-copy clusters | 423 |
| **core list** | **12** |
| + extended | 16 |
| + granular | 100 |

**Core:** SGOV (T-bills), SPYM (S&P 500), IDEV (developed ex-US), IEMG
(emerging), AGG (aggregate bonds), SPTL (long Treasuries), SCHP (TIPS), SCYB
(high yield), SCHH (REITs), PDBC (commodities), IAUM (gold), KMLM (managed
futures). The full table, the reasons each candidate was dropped, and the
evidence are in [output/universe_2026-11-27.md](output/universe_2026-11-27.md).
The year-by-year lists are in [output/history.md](output/history.md).

What the statistics removed, measured out of sample:

| Candidate | Reproduced by | R² |
|---|---|--:|
| VT (total world) | 0.54 S&P 500 + 0.26 developed + 0.11 emerging | 1.00 |
| AOR (60/40 fund) | S&P 500, AGG, developed, emerging, high yield | 0.99 |
| Mid-cap blend | 0.82 small caps + 0.12 value | 0.98 |
| Mortgage-backed bonds | 0.87 × AGG | 0.96 |
| IG corporates (VCIT) | 0.94 × AGG | 0.95 |
| Intermediate Treasuries (VGIT) | 0.86 × AGG | 0.94 |

### Sanity check: does a longer list help?

The pipeline's point-in-time lists were fed to the naive optimizer from the
review: maximise growth with the worst rolling-12-month loss capped at 10%,
re-optimised each December on data since 2007, then held for the next year.
The test period is 2012–2026, and each year uses the list as built that
December.

| List | Candidates per year | Promised | Delivered | Worst year | 12-month windows past −10% |
|---|--:|--:|--:|--:|--:|
| core | 11–13 | 8.1% | 5.5% | −17.8% | 10% |
| core + extended | 14–21 | 8.6% | 5.0% | −21.2% | 12% |
| all three | 41–63 | 12.7% | 5.6% | −25.4% | 22% |

A longer list buys a bigger promise and more breaches, not more return,
matching the earlier hand-picked 3/9/41-fund test. The core list performs like
the hand-picked 9-fund list (5.8%, 8%), but here it was chosen without
hindsight. The weak link is the optimizer, not the list.
(Script: `review/evidence/wf_pipeline_lists.py`. Managed futures sit out of
this test because no ETF chain reaches back to 2007.)

## Pipeline

| Step | What | How | Module |
|---|---|---|---|
| 1 | Catalogue | Every US ETF on Yahoo's screener with net assets, cost, volume and launch date (~25 requests). Categories in bulk, one screener query per Morningstar category; per-fund lookups only for the rest | `sources.py` |
| 2 | Eligibility | ≥3 years of prices and ≥$5M/day traded, both measured **at the as-of date**. ≥$100M net assets and ≤1% cost use today's values, so they apply to the latest build only. Not leveraged, inverse or an ETN; category allowed | `rules.py`, `categories.py` |
| 3 | Near-copies | Complete-linkage clusters: every pair has weekly correlation ≥0.97 **and** volatilities within 1.25× over the trailing 3 years. Representative = cheapest member trading ≥$25M/day | `stats.py` |
| 4 | Candidates | **Core:** one per core asset class, broadest first (`CORE_ORDER`). **Extended:** one flagship per other category. **Granular:** every other cluster | `build.py` |
| 5 | Distinct | Walk the candidates in order. Keep one only if the kept funds (long-only, no borrowing, the 12 most correlated) reproduce ≤90% of its weekly variance (≤80% for granular), measured out of sample, and leave ≥1.5%/yr unexplained | `stats.py` |
| 6 | History | Each exposure's returns come from its longest-lived near-copy, then the next oldest where that one has no data. The representative is what to buy today, but a younger fund may have tracked something else before it became a copy: SPYM (formerly SPLG) followed another large-cap index until 2017 | `returns.py` |

Lists are **nested**: core ⊂ core+extended ⊂ all three. A portfolio method can
be scored on each, so whether a longer list helps is a measurement, not an
assumption.

## The one human judgement: category policy

`categories.py` maps ~130 Morningstar categories (not tickers) to a tier:

- **core**: asset-class building blocks (US/intl/EM stocks, aggregate bonds,
  Treasuries by maturity, TIPS, IG and HY credit, REITs, broad commodities,
  gold, managed futures, cash), plus the order they're judged in
- **extended**: style and size tilts, other bond sectors, alternatives,
  currencies
- **granular**: single sectors, countries and commodities, global-equity
  mixes
- **muni**, **crypto**: opt-in per spec
- **exclude**: leveraged/inverse, allocation and target-date funds (mixes of
  listed exposures), option-income and buffer funds (path-dependent; worth
  modelling as strategies later), term-maturity funds, single-state munis

A new fund inherits its category's decision without any code change. Funds
whose category the policy doesn't know are reported as *unclassified*,
largest first. Today these are thematic funds such as copper, uranium and
lithium, plus single-stock option-income funds. That's natural work for an
LLM pass over fund descriptions, kept outside the deterministic path.

## Design choices, and what was tried and rejected

Each of these came from a problem seen in real output while building this.
The numbers quoted are from those runs, and the tests pin the behaviour.

- **Scale-free near-copy test.** Correlation alone would merge IEF with IEI
  (same direction, 1.6× the volatility). Requiring similar volatility keeps
  them apart, and step 5 then decides whether either adds anything.
- **Unlevered replication.** "Reproducible" means a long-only mix of kept
  funds plus cash, with weights summing to at most 1. A lower-volatility
  version of a kept fund is reproducible; a higher-volatility one is not,
  unless you borrow. Without the cap, IEF was explained as 1.18 × a core bond
  fund.
- **Out-of-sample fit, capped regressors.** On 156 weekly returns, ordinary
  least squares on 150 kept funds "explains" 97% of pure noise, and
  long-only 48%. So fits use the 12 most correlated kept funds, chosen on
  alternate weeks and scored on the weeks in between.
- **Broadest first, no backward pruning.** A backward pass that dropped any
  fund the later ones reproduce threw out AGG (as 0.46 short TIPS + 0.35 long
  Treasuries + 0.16 high yield), VTV and VB in favour of narrower funds, so
  it was removed. Ranking core classes by traded value had the same effect,
  letting LQD and TLT in before AGG. Hence the fixed `CORE_ORDER`.
- **Flagships, not "everything distinct".** Statistical distinctness alone
  favours idiosyncratic funds. At the stricter bar, ARKK (R² 0.54) stayed
  while large-cap growth (0.88) was dropped. So core and extended take one
  flagship per asset class or category: the cluster closest to the group's
  average of volatility-scaled returns, among clusters trading ≥10% of the
  group leader. "Most traded" picked ARKK for mid-cap growth and the Dow for
  large value. An unscaled average let a 2×-volatile options fund (IVOL)
  "typify" TIPS.
- **Importance = dollar volume traded**, summed over a cluster. It's
  ETF-specific and point-in-time. Yahoo's net assets are fund-level (Vanguard
  ETFs include their mutual-fund share classes) and exist only for today.
- **Cash** is the cheapest liquid fund in the lowest-volatility band of the
  cash category. The band adapts: T-bill funds were more volatile in 2022. If
  no T-bill ETF has 3 years of history (2008–09), there is no cash fund and
  methods should use the T-bill rate. Cash is never used as a regressor,
  because demeaned T-bill returns are noise.

## Known limits

- **Survivorship.** The catalogue lists today's funds, so funds that closed
  are missing from past dates. This matters little for broad exposures,
  since a closed S&P 500 clone has a living twin.
- **Today's metadata.** Category, cost and net assets are today's values.
  Past builds skip the size and cost filters rather than use them with
  hindsight. Liquidity, history, correlations and flagships are
  point-in-time. The representative is the cheapest fund at today's fees.
- **Prefilter.** Prices are downloaded only for funds with ≥$50M of net
  assets today.
- **Yahoo.** The data is free but unofficial. Four parallel per-fund lookups
  tripped its rate limit for ~15 minutes, so lookups now run one at a time
  with a pause. Two category names (e.g. "Diversified Emerging Mkts") return
  nothing from the screener but do appear in per-fund data, which the
  fallback handles. The cache makes everything after `fetch` offline.
- **History before ETFs.** Chains use ETFs only, so most exposures start
  between 1993 and 2007, and managed futures only in 2019. Mutual-fund
  stand-ins (VFINX, RYMFX, …) would extend this; they're a later addition.
- **Flagship churn.** Groups with 2–3 eligible funds, such as managed
  futures, can switch flagship between years (DBMF, then KMLM). Near-copy
  representatives also rotate as the cheapest member changes. The exposure
  is the same.
