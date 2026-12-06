import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd
from lib import load_prices
px = load_prices().loc["2021-01-01":"2026-10-31"]
d = px.pct_change(fill_method=None)
pairs = [("SPY", "VOO", "S&P 500 funds"), ("VTI", "VOO", "Total US vs S&P 500"), ("VEA", "IEFA", "Intl developed"),
         ("VWO", "IEMG", "Emerging markets"), ("IEF", "VGIT", "Intermediate Treasuries"), ("AGG", "BND", "US aggregate bonds"),
         ("TIP", "SCHP", "TIPS"), ("GLD", "IAU", "Gold"), ("DBC", "PDBC", "Broad commodities"),
         ("DBMF", "KMLM", "Managed futures"), ("DBMF", "AQMIX", "Managed futures"), ("KMLM", "AQMIX", "Managed futures")]
print("Daily-return correlation, 2021-01 .. 2026-10 (1.00 = moves identically)")
for a, b, label in pairs:
    x = d[[a, b]].dropna()
    print(f"  {label:26s} {a:5s} vs {b:5s}  rho = {x[a].corr(x[b]):.3f}   ({len(x)} days)")
