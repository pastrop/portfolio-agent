import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd, numpy as np
from lib import load_prices, monthly_returns, book_returns, metrics, OPTION_TOKENS
from books import BOOKS, SLEEVE

px = load_prices(); m = monthly_returns(px)
START, END = "2007-03-31", "2026-10-31"
rf = m["^IRX"]
rows = []
cal = {}
for name, (alloc, cap, cr, cdd) in BOOKS.items():
    r = book_returns(alloc, m, START, END)
    k = metrics(r, rf)
    cal[name] = k["cal_years"]
    eq = sum(v for t, v in alloc.items() if SLEEVE.get(t, "").startswith(("US equity", "Intl", "Emerging")))
    rows.append({"book": name, "equity%": eq, "cap": cap, "claimed_ret": cr, "claimed_dd": cdd,
                 "CAGR": k["cagr"], "vol": k["vol"], "worst_cal": k["worst_cal_year"], "yr": k["worst_cal_year_at"],
                 "worst_12m": k["worst_roll12"], "12m_end": k["worst_roll12_end"], "maxDD": k["max_dd"], "sharpe": k["sharpe"],
                 "yrs_breach": int((k["cal_years"] < -cap).sum()), "n_yrs": len(k["cal_years"])})
df = pd.DataFrame(rows).set_index("book")
pd.set_option("display.width", 250)
fmt = df.copy()
for c in ["equity%","cap","claimed_ret","claimed_dd","CAGR","vol","worst_cal","worst_12m","maxDD"]:
    fmt[c] = fmt[c].map(lambda x: "" if x is None or (isinstance(x,float) and np.isnan(x)) else f"{x:+.1%}" if c in ("worst_cal","worst_12m","maxDD") else f"{x:.1%}")
fmt["sharpe"] = fmt["sharpe"].map(lambda x: f"{x:.2f}")
print(f"Window {START} -> {END}, monthly rebalanced, spliced long-history proxies; option legs modeled as cash\n")
print(fmt.to_string())
print("\nCalendar-year returns (selected years):")
ct = pd.DataFrame(cal)
print(ct.loc[[2008, 2009, 2013, 2018, 2020, 2022, 2025]].map(lambda x: f"{x:+.1%}").to_string())
df.to_pickle(os.path.join(os.path.dirname(__file__), "..", "data", "books_metrics.pkl"))

# sleeve presence matrix
print("\nSleeve weights by run (Generator factor map):")
sl = {}
for name, (alloc, *_ ) in BOOKS.items():
    d = {}
    for t, w in alloc.items():
        s = SLEEVE.get(t, "Option overlay" if any(x in t for x in OPTION_TOKENS) else "other")
        d[s] = d.get(s, 0) + w
    sl[name.split(" (")[0]] = d
st = pd.DataFrame(sl).fillna(0)
order = ["US equity","US equity tilt","Intl developed","Emerging mkts","Gold","Managed futures","Commodities","Rates","TIPS","T-bills","Option overlay"]
st = st.reindex(order)
print(st.map(lambda x: "  -  " if x == 0 else f"{x:5.0%}").to_string())
print("sleeves used per run:", (st > 0).sum().to_dict())
