import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd, numpy as np
from lib import load_prices, monthly_returns, spliced, metrics, book_returns
from optimizer import optimize
from books import BOOKS

px = load_prices(); m = monthly_returns(px)
START, END = "2007-03-31", "2026-10-31"
UNIV = ["VTI", "VTV", "IJR", "VNQ", "VEA", "VWO", "GLD", "DBMF", "DBC", "IEF", "TLT", "AGG", "HYG", "TIP", "SGOV"]
R = pd.DataFrame({t: spliced(t, m) for t in UNIV}).loc[START:END].dropna()
print(f"universe {UNIV}\nsample {R.index[0].date()} -> {R.index[-1].date()} ({len(R)} months)\n")
safe = UNIV.index("SGOV")
rf = m["^IRX"]

# ---- 1) In-sample optimum vs the tool's books, same universe, same data ----
print("IN-SAMPLE (2007-2026) — optimizer max-growth portfolio for each loss cap (worst rolling-12m loss <= cap):")
for cap in (0.05, 0.10, 0.15):
    w = optimize(R.to_numpy(), cap, safe_idx=safe, rule="roll12")
    p = pd.Series(R.to_numpy() @ w, index=R.index)
    k = metrics(p, rf)
    hold = {t: round(x, 3) for t, x in zip(UNIV, w) if x > 0.004}
    print(f"  cap {cap:.0%}: CAGR {k['cagr']:.1%} vol {k['vol']:.1%} worst yr {k['worst_cal_year']:+.1%} worst 12m {k['worst_roll12']:+.1%} maxDD {k['max_dd']:+.1%} Sharpe {k['sharpe']:.2f}")
    print(f"           {hold}")

# ---- 2) Walk-forward: re-optimize each Dec on data to date, hold next calendar year ----
print("\nWALK-FORWARD (estimate on all data up to Dec of year Y-1, hold year Y; first OOS year 2012):")
for cap in (0.05, 0.15):
    oos = []
    weights = {}
    for Y in range(2012, 2027):
        est = R.loc[:f"{Y-1}-12-31"]
        w = optimize(est.to_numpy(), cap, safe_idx=safe, rule="roll12", restarts=8, seed=Y)
        weights[Y] = w
        hold = R.loc[f"{Y}-01-01":f"{Y}-12-31"]
        oos.append(pd.Series(hold.to_numpy() @ w, index=hold.index))
    oos = pd.concat(oos)
    k = metrics(oos, rf)
    W = pd.DataFrame(weights, index=UNIV).T
    print(f"  cap {cap:.0%}: OOS {k['start']}..{k['end']}: CAGR {k['cagr']:.1%} vol {k['vol']:.1%} worst yr {k['worst_cal_year']:+.1%} ({k['worst_cal_year_at']}) worst 12m {k['worst_roll12']:+.1%} maxDD {k['max_dd']:+.1%} Sharpe {k['sharpe']:.2f}")
    print("     avg weights:", {t: f"{v:.0%}" for t, v in W.mean().items() if v > 0.01})
    print("     OOS calendar years:", {y: f"{v:+.1%}" for y, v in k["cal_years"].items()})
    # same-period comparison: tool books + simple mixes held statically
    for name in ["Jun03 (5y, 5% cap)", "Jun09 Fable (5y, 5% cap)", "Jun13 (5y, 5% cap)"] if cap == 0.05 else ["Aug14 final (10y, 15% cap)", "Aug14 refined, rejected (10y, 15% cap)"]:
        kb = metrics(book_returns(BOOKS[name][0], m, "2012-01-01", END), rf)
        print(f"     vs {name:40s} same period: CAGR {kb['cagr']:.1%} worst yr {kb['worst_cal_year']:+.1%} worst 12m {kb['worst_roll12']:+.1%} Sharpe {kb['sharpe']:.2f}  (built in 2026 with hindsight)")
    for nm, alloc in ({"20/80 VTI/T-bills": {"VTI": .2, "SGOV": .8}} if cap == .05 else {"60/40 VTI/AGG": {"VTI": .6, "AGG": .4}}).items():
        kb = metrics(book_returns(alloc, m, "2012-01-01", END), rf)
        print(f"     vs {nm:40s} same period: CAGR {kb['cagr']:.1%} worst yr {kb['worst_cal_year']:+.1%} worst 12m {kb['worst_roll12']:+.1%} Sharpe {kb['sharpe']:.2f}")
