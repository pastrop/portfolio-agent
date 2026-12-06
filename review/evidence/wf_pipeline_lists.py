"""Does a longer candidate list help?  The fund-universe pipeline's own point-in-time lists.

Same method as universe_size.py: maximise growth s.t. worst rolling-12m loss <= 10%,
estimated on all monthly data since 2007-05, re-optimised every December, held for the
next year (2012-2026).  The candidate list each December is the pipeline's list AS BUILT
THAT DECEMBER: core, core+extended, core+extended+granular.  Exposures need spliced
history back to the estimation start; younger ones sit out until they have it.
Cash = SGOV -> BIL.

Needs the pipeline cache and history:  python -m universe fetch && python -m universe history
(run from the repo root), then:          python -I wf_pipeline_lists.py   (from this folder)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT]

import numpy as np
import pandas as pd

from lib import metrics
from optimizer import optimize
from universe import returns, sources

START, CAP = "2007-05-31", 0.10
FAST = dict(restarts=3, steps=(0.05, 0.02, 0.01))
adj, _ = sources.load_prices()
hist = json.load(open(os.path.join(ROOT, "universe", "output", "history.json")))
by_year = {int(r["as_of"][:4]): r for r in hist if r["as_of"][5:7] == "12"}
cash = returns.monthly_returns(["SGOV", "BIL"], adj)

_cache: dict[str, pd.Series] = {}


def mret(chain):
    key = "|".join(chain)
    if key not in _cache:
        _cache[key] = returns.monthly_returns(chain, adj)
    return _cache[key]


LEVELS = {"core": ("core",), "core+extended": ("core", "extended"),
          "all three": ("core", "extended", "granular")}
for name, levels in LEVELS.items():
    oos, promised, sizes, held = [], [], [], []
    for Y in range(2012, 2027):
        rec = by_year[Y - 1]
        syms = [s for lvl in levels for s in rec["lists"][lvl] if s != rec["cash"]]
        R = pd.DataFrame({s: mret(rec["chains"][s]) for s in syms}).loc[START:]
        R = R.loc[:, R.loc[:f"{Y - 1}-12-31"].notna().all()]   # full history since START
        R["CASH"] = cash.reindex(R.index)
        est = R.loc[:f"{Y - 1}-12-31"].dropna()
        hold = R.loc[f"{Y}-01-01":f"{Y}-12-31"].fillna(0.0)
        w = optimize(est.to_numpy(), CAP, safe_idx=list(R.columns).index("CASH"), seed=Y, **FAST)
        pe = est.to_numpy() @ w
        promised.append((1 + pe).prod() ** (12 / len(pe)) - 1)
        oos.append(pd.Series(hold.to_numpy() @ w, index=hold.index))
        sizes.append(R.shape[1])
        held.append(int((w > .004).sum()))
    oos = pd.concat(oos)
    k = metrics(oos)
    r12 = (1 + oos).rolling(12).apply(np.prod, raw=True) - 1
    print(f"{name:15s} candidates/yr {min(sizes)}-{max(sizes)} (held {min(held)}-{max(held)}): "
          f"promised {np.mean(promised):.1%} -> delivered {k['cagr']:.1%}/yr, "
          f"worst year {k['worst_cal_year']:+.1%} ({k['worst_cal_year_at']}), "
          f"worst 12m {k['worst_roll12']:+.1%}, 12m windows beyond -{CAP:.0%}: "
          f"{np.mean(r12.dropna() < -CAP):.0%}  [{oos.index[0]:%Y-%m}..{oos.index[-1]:%Y-%m}]")
