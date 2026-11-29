# Portfolio Agent: review and improvement plan

*2026-11-26. No LLM calls were made, so $0 of the $10 budget is spent. Every number below comes from the tool's saved outputs and deterministic backtests on Yahoo Finance data. The scripts are in [`evidence/`](evidence/README.md).*

## Bottom line

The output is predictable for a structural reason: the Generator's prompt sets the portfolio, not the data. All six saved runs (June–August) return the ten-sleeve template that the prompt spells out, and mostly only the equity share changes between them. The risk numbers attached to each portfolio are the model's own claims and are often wrong. Three of the five 5%-cap portfolios lost 13–19% in 2008. The 15%-cap portfolio lost 22% that year, yet the tool's own checks reported it as compliant.

The largest gain available doesn't come from a better prompt. A yearly loss limit is a floor problem, and over 1985–2025 simple dynamic rules beat the best static mix by 1–4 points a year at the same calendar-year limit. A naive optimizer is not the answer either: run walk-forward against a 5% cap, it lost about 18% in 2013 and again in 2022. The recommendation is a deterministic engine, validated walk-forward, that does the numbers, with the LLM moved to the edges: turning the goal into a spec, writing forward-looking scenarios, and explaining results.

## 1. How it works today

- **Planner** (Sonnet 5 with web search) expands a one-line goal into a prose spec.
- **Generator** (Opus 5, effort max, no tools) writes the weights, the expected return and the expected max drawdown "from memory" ([agents.py:196-198](../agents.py#L196-L198)). It follows a hard-coded factor map that allows one sleeve per factor ([agents.py:214-260](../agents.py#L214-L260)).
- **Evaluator** (Opus 5, effort max) is told to backtest 2008, 2020 and 2022, then grades five 1–10 criteria. Two deterministic gates (growth ceiling, factor budget) can veto a pass.
- **Selection and refinement.** After 3 rounds, the passing round whose *claimed* drawdown is closest to the cap wins ([harness.py:561-586](../harness.py#L561-L586)). The **Refiner** (Opus 5 with backtests) revises that portfolio. The revision is promoted only if it passes and its *claimed* drawdown is under the cap ([harness.py:1011-1018](../harness.py#L1011-L1018)).
- **Post-processing, no LLM:** pricing, a bootstrap risk profile, correlations, and a loss-floor backtest. None of these feed back into the choice.

In short, the LLM sets the weights and the risk figures. Computed numbers reach the model only as the Evaluator's context, or after the choice is already made.

## 2. Where it falls short

### F1. The output is the prompt's template

Weight per sleeve in each saved run. Five runs used a 5% cap with a 5-year horizon, and Aug 14 used a 15% cap with a 10-year horizon:

| Sleeve | Jun 3 | Jun 6 | Jun 7 (Opus) | Jun 9 (Fable) | Jun 13 | Aug 14 | Aug 14 refined |
|---|--:|--:|--:|--:|--:|--:|--:|
| US equity | 9% | 20% | 18% | 14% | 20% | 18% | 22% |
| One US equity tilt | 2% | 21% | 10% | 6% | 10% | 9% | 9% |
| Intl developed | 4% | 8% | 8% | 3% | 8% | 15% | 8% |
| Emerging markets | 3% | 5% | 4% | 1% | 5% | 9% | 4% |
| Gold | 13% | 6% | 7% | 8% | 7% | 11% | 13% |
| Managed futures | 13% | – | 7% | 12% | – | 12% | 14% |
| Commodities | 2% | 3% | 3% | – | 5% | 8% | 4% |
| Rates (one sleeve) | 14% | 15% | 20% | 20% | 10% | 7% | 15% |
| TIPS | 7% | 10% | 10% | 18% | 18% | 6% | 6% |
| T-bills | 33% | 10% | 13% | 18% | 17% | 4% | 4% |
| Option "overlay" | – | 2% | – | – | – | 1% | 1% |

Every run holds 9–11 of the same sleeves, which is exactly the prompt's map. What changes between runs is mostly the equity share, which ranges from 18% to 54%. You could build these by hand because the prompt already describes them.

### F2. The risk numbers are claims, and often wrong

Backtest from March 2007 to October 2026, rebalanced monthly. Young ETFs are spliced onto long-history funds (DBMF onto the RYMFX managed-futures fund, SGOV onto T-bills), and option "legs" count as cash.

| Run (cap) | Claimed max loss | 2008 calendar year | Worst 12 months | Chance a year breaches the cap* |
|---|--:|--:|--:|--:|
| Jun 3 (5%) | 4.5% | −4.7% | −10.5% | 3.4% |
| Jun 6 (5%) | – | −19.3% | −27.3% | 8.7% |
| Jun 7 Opus (5%) | – | −12.8% | −20.3% | 7.0% |
| Jun 9 Fable (5%) | 4.6% | −5.2% | −11.4% | 2.9% |
| Jun 13 (5%) | 4.7% | −16.8% | −23.9% | 7.7% |
| Aug 14 shipped (15%) | 14.2% | −22.1% | −30.3% | 4.6% |
| Aug 14 refined, discarded (15%) | 14.2% | −14.5% | −23.1% | 2.0% |

\*6-month block bootstrap of the 2007–2026 monthly returns, 20,000 one-year paths.

### F3. The tool's own checks certify breaches

I re-ran the repo's own deterministic code on the Aug 14 run (15% cap). [`evidence/tool_checks.py`](evidence/tool_checks.py) reproduces these results.

- **Loss-floor check.** The portfolio lost 22.6% in 2008, but only 87% of it had 2008 data, because DBMF has no long-history proxy. The check silently drops any year below 90% coverage ([loss_floor.py:50](../loss_floor.py#L50), [loss_floor.py:200-211](../loss_floor.py#L200-L211)). The report headline therefore reads "organically compliant, worst −5.2% (2022)".
- **Risk profile.** The same gap shrinks the sample to 2019–2026, which was a bull market. As shipped, it reports a 1-in-100 one-year loss of −10% and a 10-year median of +191%. With one proxy added (DBMF → RYMFX), the sample reaches back to 2007 and those figures become −25% and +94%.
- **Selection and promotion** both use the LLM's claimed drawdown. Neither ever uses a computed one.
- **The compliant portfolio was thrown away.** The Refiner's version lost 14.5% in 2008, inside the 15% cap. The Evaluator passed it (7.4 average, `passed: true`). The factor-budget gate then vetoed it for holding IEF and TLT together ([harness.py:345-394](../harness.py#L345-L394)). The tool shipped the −22% portfolio instead, labelled "Passed QA: False".

### F4. Simple mixes match or beat it where it matters

Same 2007–2026 window. For each run, I compared it with the best plain stock + bond or stock + T-bill mix whose worst calendar year is no worse.

- **Aug 14 (15% cap).** The tool's portfolio returned 6.7% a year, with a worst year of −22.1%. A plain 60/40 of VTI/AGG returned 7.9%, with a worst year of −21.2% and a worst 12 months of −27.5% (versus −30.3%). A 67/33 VTI/IEF mix returned 8.6% with the same worst year.
- **Jun 6 and Jun 13 (43–54% equity).** VTI/IEF or VTI/AGG mixes beat them by 0.6–1.8 points a year.
- **Jun 3 and Jun 9 (≤24% equity).** Here the template won, by about 2 points a year over stocks + T-bills, because gold, Treasuries and managed futures all rallied in 2008. The template is sensible. It's also textbook.

### F5. A yearly loss limit is a floor problem, and static portfolios are the wrong shape for it

Test setup: S&P 500 fund plus T-bills, daily data from 1985 to 2025. The period covers 1987, 2000–02, 2008, 2020 and 2022, and each trade costs 5 basis points. The table shows the best annual return with no calendar year worse than the cap:

| Cap | Best static mix | Annual-reset floor (CPPI, multiplier 5) | 10-month trend filter |
|---|--:|--:|--:|
| 5% | 4.7% (15% stocks) | 5.7% | 7.3% |
| 10% | 5.8% (28% stocks) | 7.7% | 10.2% |
| 15% | 6.9% (41% stocks) | 9.2% | 10.2% |

- **Stricter rolling-12-month definition.** The edge shrinks but still holds. At a 5% cap the three approaches return 4.4%, 4.7% and 5.5%. At a 15% cap they return 6.2%, 7.2% and 7.9%.
- **Sub-periods.** At a 5% cap the trend rule beat the static mix by 2.2 points in 1985–2007. It beat it by 3.2 points in 2008–2026, after the rule was published in 2007.
- **What the tool can produce.** The current architecture can only output a static allocation.

### F6. A stochastic problem handled as a deterministic one

- **Only three years are checked.** The prompts and the loss-floor check test the constraint on three calendar years (2008, 2020, 2022), and the loop then tunes against exactly those years. On Aug 14 the Evaluator itself wrote that the portfolio "looks reverse-engineered from" 2022.
- **Point claims instead of probabilities.** The tool reports a single figure ("expected max drawdown 4.7%"). The honest answer is a probability: that portfolio has roughly an 8% chance of breaching 5% in any given year.
- **No out-of-sample test is possible for LLM-picked portfolios,** because the model has already seen the history it's being tested on.
- **A naive optimizer fails out of sample.** I re-optimized each December on the data to date (historical means, 5% cap) and held the result for the next year. That returned 3.7% a year, with −17.9% in 2013 and −17.6% in 2022, because it chased 2008's winners (long Treasuries and gold). In-sample, the same optimizer looked excellent: 5.4% a year with a −5.0% worst 12 months. The hard part is estimation and validation, not the solver.

### F7. Reliability and cost

- **Runs often end in a fallback.** Six runs have a recorded outcome (June 14 from the session notes, plus five of the runs above). In 3 of them (June 7, June 14 and Aug 14), no Generator round passed the tool's own QA.
- **Lost Generator calls.** On Aug 14, 2 of 3 Generator calls returned no portfolio that could be parsed. The third round came back empty and was scored 1/10. Traces don't keep each round's raw text, so the cause can't be diagnosed.
- **No token usage is logged.** My rough estimate for a default run is $7–15. That's 9 Opus calls at max effort, with tool loops that resend the full history every round and no prompt caching. The figure is not measured.
- **Outdated model and tool versions.** Moving `claude-opus-5` to `claude-opus-5-5` costs 20% less ($4/$20 vs $5/$25 per million tokens) ([api.py:40-44](../api.py#L40-L44)). The web-search tool also has a newer version ([tools.py:76-80](../tools.py#L76-L80)).

## 3. Improvements, ranked

| # | Improvement | Impact | Effort | Evidence |
|--:|---|---|---|---|
| 1 | **Make the checks honest.** Use long-history proxies everywhere. Never drop a stress year silently; report "unverifiable" instead. Select and promote on computed losses. Turn the factor gate from a veto into a penalty. Define "annual loss" explicitly and test every rolling 12-month window. | High (output is misleading today) | Small | F3 |
| 2 | **Walk-forward scoreboard with required baselines:** stocks + T-bills, 60/40, 40/60, risk parity, CPPI. Nothing ships unless it beats them out of sample. | High (the only way to know a change helped) | Medium | F4, F6 |
| 3 | **Dynamic loss-control strategies** (annual-reset floor, trend, volatility targeting) as candidates alongside static mixes. | High: +1–4 points/yr at an equal calendar-year cap, +0.3–1.7 on rolling 12 months | Medium | F5 |
| 4 | **State the constraint as a probability and return a menu.** For example: "x% chance of losing more than 5% in a year; each extra point of breach risk buys y% a year." | Medium–High (the non-obvious answer you can't produce by hand) | Small–Medium (the bootstrap exists) | F2, F6 |
| 5 | **Re-architect.** A deterministic engine chooses weights and rules. The LLM handles goal → spec, forward-looking scenarios, ideas to test, and plain-English explanation. | High | Large | F1, F2, F7 |
| 6 | **Forward-looking return assumptions** (current yields, valuations) with shrinkage, instead of LLM-recalled or trailing-history means. | Medium | Medium | F6 walk-forward. The Aug 14 report itself shows 6.8% (LLM) next to a +12% 1-year median (2019–26 bootstrap). |
| 7 | **Cost and reliability hygiene.** Log usage and keep each round's raw text. Use structured outputs instead of regex JSON parsing, and prompt caching in tool loops. Move to Opus 5.5 and lower effort where it doesn't change results. | Medium (cost), Low (quality) | Small | F7 |
| 8 | **Model real hedges and widen the universe.** Price option overlays from implied volatility, or use listed hedge or buffer ETFs. Remove the ~90 hard-coded tickers the classifiers depend on. | Medium | Medium–Large | Option legs are pseudo-tickers (`SPX_PUT_SPREAD`) that every check drops. Unknown tickers default to "growth". |

Items 1–4 make up the deterministic core of item 5, so they are the route to it rather than a detour.

### Where the LLM should sit

- **Keep:**
  - Turning a vague goal into a precise spec, and asking for what's missing: the loss definition, confidence level, taxes, account types, current holdings, cash needs.
  - Writing forward-looking stress scenarios that history doesn't contain, such as an AI-capex unwind with sticky 3% inflation, as factor shocks the engine can apply.
  - Proposing instruments or strategies to test, and challenging data coverage and proxy choices.
  - Explaining the menu of trade-offs, and what changed since the last review.
- **Stop:** choosing weights, estimating returns or drawdowns, and grading portfolios on 1–10 scales. The project made this move once already, when correlations went from LLM recall to computation in June. Weights and risk figures need the same change.

## 4. Caveats

- **No LLM runs.** There is no API key on this machine. The analysis uses the six saved outputs plus deterministic backtests.
- **Limits of the backtests:**
  - They cover a single historical path.
  - Proxies are approximations: RYMFX for DBMF, TIP for short-term TIPS funds, the 13-week T-bill rate before 2007.
  - No taxes. Option overlays are counted as cash.
  - Portfolios are rebalanced monthly. Dynamic tests charge 5 basis points per trade.
- **CPPI limits.** It bounds calendar-year losses only; rolling 12-month losses can roughly double. It also carries gap risk and trades more, which a taxable account would feel.
- **Small sample.** Six runs, mostly at one setting, is thin evidence for "predictable". A variance study would firm it up. Generator-only calls cost an estimated $0.3–0.7 each, so 10–15 of them fit the budget. Full runs probably don't, at an estimated $7–15 each. Either needs an API key.

## 5. Proposed next step (needs your approval)

Prototype items 1–3 on a new branch at no LLM cost. That means an `engine/` package with three parts:

- the spliced long-history data loader
- a strategy library: static, risk parity, CPPI, trend
- a walk-forward evaluator that scores each strategy against the baselines and reports the chance of breaching the cap

That becomes the scoreboard any later LLM change has to beat. The three check fixes in F3 are small and could ship as their own PR first.
