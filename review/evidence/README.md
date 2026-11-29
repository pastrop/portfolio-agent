# Evidence scripts for the review

No LLM calls and no API key; data comes from Yahoo Finance through yfinance. Run them with the project's venv from this directory:

```bash
python -I fetch.py ../data/prices.pkl      # one-time download (~60 tickers, 1985 to today)
python -I eval_books.py                    # past tool outputs: claimed vs realized risk, sleeve matrix
python -I baselines.py                     # each output vs the best 2-asset mix at equal risk
python -I run_opt.py                       # in-sample vs walk-forward optimizer on the same universe
python -I dynamic.py                       # static vs annual-reset CPPI vs 10-month trend, 1985-2025
python -I dynamic_robust.py                # rolling-12m definition + sub-period stability
python -I breach_prob.py                   # bootstrap P(annual loss > cap) per past output
python tool_checks.py                      # the tool's own loss_floor / risk code on the Aug 14 book
python -I dupes.py                         # daily correlation of same-category funds (near-copies)
python -I universe_size.py                 # 3 vs 9 vs 41 hand-picked funds: hindsight vs walk-forward
python -I wf_pipeline_lists.py             # same test on the fund-universe pipeline's point-in-time lists
                                           #   (needs `python -m universe fetch` and `history` first)
```

`books.py` holds the seven portfolios. They were taken from `harness_output_aug14_2026.json` and the dashboards in `viz/generated/`.
