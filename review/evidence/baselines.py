import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd, numpy as np
from lib import load_prices, monthly_returns, book_returns, metrics
from books import BOOKS

px = load_prices(); m = monthly_returns(px)
START, END = "2007-03-31", "2026-10-31"
rf = m["^IRX"]
bm = pd.read_pickle(os.path.join(os.path.dirname(__file__), "..", "data", "books_metrics.pkl"))

def frontier(risky, safe):
    out = []
    for e in np.round(np.arange(0, 1.0001, 0.01), 2):
        alloc = {risky: e, safe: 1 - e} if 0 < e < 1 else ({risky: 1.0} if e == 1 else {safe: 1.0})
        k = metrics(book_returns(alloc, m, START, END))
        out.append({"e": e, "cagr": k["cagr"], "worst_cal": k["worst_cal_year"], "worst_12m": k["worst_roll12"], "maxdd": k["max_dd"]})
    return pd.DataFrame(out)

fronts = {"VTI+T-bills": frontier("VTI", "SGOV"), "VTI+IEF": frontier("VTI", "IEF"), "VTI+AGG": frontier("VTI", "AGG")}

def best_at(front, cap_col, level):
    ok = front[front[cap_col] >= level]
    return ok.loc[ok["cagr"].idxmax()] if len(ok) else None

print(f"Window {START} -> {END}. For each tool output: the best trivial 2-asset mix whose risk is NO WORSE.\n")
rows = []
for name, r in bm.iterrows():
    row = {"book": name, "book CAGR": r["CAGR"], "book worst yr": r["worst_cal"], "book worst 12m": r["worst_12m"]}
    for fname, f in fronts.items():
        b = best_at(f, "worst_cal", r["worst_cal"] - 1e-9)
        b12 = best_at(f, "worst_12m", r["worst_12m"] - 1e-9)
        row[f"{fname} (same worst yr)"] = f"{b['cagr']:.1%} @{b['e']:.0%} eq" if b is not None else "no mix qualifies"
        row[f"{fname} (same worst 12m)"] = f"{b12['cagr']:.1%} @{b12['e']:.0%} eq" if b12 is not None else "no mix qualifies"
    rows.append(row)
df = pd.DataFrame(rows).set_index("book")
for c in ["book CAGR", "book worst yr", "book worst 12m"]:
    df[c] = df[c].map(lambda x: f"{x:+.1%}")
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 20)
print(df.to_string())

print("\nReference mixes:")
for nm, alloc in {"60/40 VTI/AGG": {"VTI": .6, "AGG": .4}, "40/60 VTI/IEF": {"VTI": .4, "IEF": .6},
                  "20/80 VTI/T-bills": {"VTI": .2, "SGOV": .8}, "100% T-bills": {"SGOV": 1.0}, "100% VTI": {"VTI": 1.0}}.items():
    k = metrics(book_returns(alloc, m, START, END), rf)
    print(f"  {nm:20s} CAGR {k['cagr']:.1%}  vol {k['vol']:.1%}  worst yr {k['worst_cal_year']:+.1%} ({k['worst_cal_year_at']})  worst 12m {k['worst_roll12']:+.1%}  maxDD {k['max_dd']:+.1%}  Sharpe {k['sharpe']:.2f}")
for nm, f in fronts.items():
    f.to_pickle(os.path.join(os.path.dirname(__file__), "..", "data", f"front_{nm.replace('+','_').replace(' ','')}.pkl"))
