"""Robustness: (a) rolling-12m definition of 'annual loss'; (b) sub-periods 1985-2007 vs 2008-2025."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import dynamic as D   # reuses data + strategy functions (prints its own table first)

def sub(w, a, b):
    s = pd.Series(w, index=D.idx).loc[a:b]
    d = s.pct_change().fillna(0); yr = (1 + d).groupby(s.index.year).prod() - 1
    me = s.resample("ME").last(); r12 = (me / me.shift(12) - 1).dropna()
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    return (s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1, yr.min(), r12.min()

print("\n(a) Same comparison, but 'annual loss' = worst ROLLING 12 months (stricter):")
for cap in (0.05, 0.10, 0.15):
    best = None
    for e in np.round(np.arange(0, 1.0001, 0.01), 2):
        c, wy, w12 = sub(D.static(e), "1985", "2026")
        if w12 >= -cap and (best is None or c > best[0]): best = (c, e, wy, w12)
    bt = None
    for e in np.round(np.arange(0.05, 1.0001, 0.05), 2):
        c, wy, w12 = sub(D.trend(e), "1985", "2026")
        if w12 >= -cap and (bt is None or c > bt[0]): bt = (c, e, wy, w12)
    # CPPI: pick the cap-parameter so that its rolling-12m loss stays within the cap
    bc = None
    for inner in np.round(np.arange(0.01, cap + 0.0001, 0.005), 3):
        for mult in (3, 4, 5):
            w, _ = D.cppi(inner, mult)
            c, wy, w12 = sub(w, "1985", "2026")
            if w12 >= -cap and (bc is None or c > bc[0]): bc = (c, inner, mult, wy, w12)
    print(f"  cap {cap:.0%}: static best {best[0]:.1%} ({best[1]:.0%} eq) | trend best {bt[0]:.1%} ({bt[1]:.0%} eq when on, worst12m {bt[3]:+.1%}) | CPPI best {bc[0]:.1%} (floor {bc[1]:.1%}, m={bc[2]}, worst12m {bc[4]:+.1%})")

print("\n(b) Sub-period stability at a 5% calendar-year cap (parameters fixed from the full-period table):")
for label, w in [("static 15% eq", D.static(0.15)), ("CPPI 5%, m=5", D.cppi(0.05, 5)[0]), ("trend 55% eq", D.trend(0.55))]:
    for a, b in (("1985", "2007"), ("2008", "2026")):
        c, wy, w12 = sub(w, a, b)
        print(f"  {label:15s} {a}-{b[:4]}: CAGR {c:.1%}  worst yr {wy:+.1%}  worst 12m {w12:+.1%}")
