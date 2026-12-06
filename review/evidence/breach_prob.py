import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from lib import load_prices, monthly_returns, book_returns
from books import BOOKS
px = load_prices(); m = monthly_returns(px)
rng = np.random.default_rng(7)
print("P(one-year loss worse than the cap) — 2007-2026 monthly sample incl. 2008, 6-month block bootstrap, 20k one-year paths")
for name, (alloc, cap, cr, cdd) in BOOKS.items():
    r = book_returns(alloc, m, "2007-03-31", "2026-10-31").to_numpy()
    n = len(r)
    starts = rng.integers(0, n - 6, size=(20000, 2))
    paths = np.stack([r[s:s + 6] for s in starts.reshape(-1)]).reshape(20000, 12)
    yr = np.prod(1 + paths, axis=1) - 1
    roll = pd.Series(r).add(1).rolling(12).apply(np.prod, raw=True).sub(1).dropna()
    print(f"  {name:40s} cap {cap:.0%}: bootstrap P(breach) {np.mean(yr < -cap):5.1%}   share of historical 12m windows breaching {np.mean(roll < -cap):5.1%}   1-in-20 year {np.percentile(yr,5):+.1%}  1-in-100 {np.percentile(yr,1):+.1%}")
