"""Does a bigger candidate list help? Same optimizer (max growth s.t. worst rolling-12m loss <= 10%),
three fund lists, judged in-sample (hindsight) and walk-forward (re-optimize each Dec, hold next year)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from lib import load_prices, monthly_returns, spliced, metrics, SPLICE
from optimizer import optimize

px = load_prices(); m = monthly_returns(px)
START, END, CAP = "2007-05-31", "2026-10-31", 0.10
UNIVS = {
    "S (3 funds)": ["VTI", "IEF", "SGOV"],
    "M (9 funds)": ["VTI", "VEA", "VWO", "IEF", "TIP", "GLD", "DBC", "DBMF", "SGOV"],
}
big = [t for t in SPLICE if t not in ("CASH",)]
Rbig = pd.DataFrame({t: spliced(t, m) for t in big}).loc[START:END]
UNIVS["L (all %d with history)" % Rbig.dropna(axis=1).shape[1]] = list(Rbig.dropna(axis=1).columns)
rf = m["^IRX"]
FAST = dict(restarts=3, steps=(0.05, 0.02, 0.01))
print(f"cap: worst rolling-12m loss <= {CAP:.0%}; sample {START}..{END}\n")
for name, U in UNIVS.items():
    R = pd.DataFrame({t: spliced(t, m) for t in U}).loc[START:END].dropna()
    safe = U.index("SGOV")
    w = optimize(R.to_numpy(), CAP, safe_idx=safe, **FAST)
    ins = metrics(pd.Series(R.to_numpy() @ w, index=R.index))
    oos, promised = [], []
    for Y in range(2012, 2027):
        est = R.loc[:f"{Y-1}-12-31"]
        wy = optimize(est.to_numpy(), CAP, safe_idx=safe, seed=Y, **FAST)
        pe = pd.Series(est.to_numpy() @ wy, index=est.index)
        promised.append((1 + pe).prod() ** (12 / len(pe)) - 1)
        hold = R.loc[f"{Y}-01-01":f"{Y}-12-31"]
        oos.append(pd.Series(hold.to_numpy() @ wy, index=hold.index))
    oos = pd.concat(oos); k = metrics(oos, rf)
    r12 = (1 + oos).rolling(12).apply(np.prod, raw=True) - 1
    print(f"{name}")
    print(f"   hindsight optimum 2007-26: CAGR {ins['cagr']:.1%}, worst 12m {ins['worst_roll12']:+.1%}  ({int((w > .004).sum())} funds held)")
    print(f"   walk-forward 2012-26: promised {np.mean(promised):.1%}/yr at decision time -> delivered {k['cagr']:.1%}/yr; "
          f"worst year {k['worst_cal_year']:+.1%} ({k['worst_cal_year_at']}), worst 12m {k['worst_roll12']:+.1%}, "
          f"12m windows beyond -{CAP:.0%}: {np.mean(r12.dropna() < -CAP):.0%}")
