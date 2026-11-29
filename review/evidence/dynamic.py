"""Static stock/T-bill mixes vs annual-reset CPPI vs 10-month trend filter, 1985-2026 daily."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from lib import load_prices

px = load_prices()
eq = px["VFINX"].dropna()                      # S&P 500 index fund, total return (adj close), from 1985
irx = px["^IRX"].reindex(eq.index).ffill()
r_eq = eq.pct_change().fillna(0.0).to_numpy()
r_cash = (irx / 100.0 / 252.0).to_numpy()
idx = eq.index
years = idx.year.to_numpy()
COST = 0.0005  # 5 bps per unit of turnover

def stats(w: np.ndarray, label: str) -> dict:
    s = pd.Series(w, index=idx)
    d = s.pct_change().fillna(0)
    yr = (1 + d).groupby(idx.year).prod() - 1
    yr = yr[yr.index < 2026]                       # full years only (1985-2025)
    yr = yr[yr.index >= 1985]
    me = s.resample("ME").last()
    roll12 = (me / me.shift(12) - 1).dropna()
    n_years = (idx[-1] - idx[0]).days / 365.25
    return {"strategy": label, "CAGR": (w[-1] / w[0]) ** (1 / n_years) - 1, "worst_yr": yr.min(), "worst_yr_at": int(yr.idxmin()),
            "yrs_beyond_cap": None, "worst_12m": roll12.min(), "maxDD": (s / s.cummax() - 1).min(), "avg_equity": None, "_yr": yr}

def static(e: float) -> np.ndarray:
    d = e * r_eq + (1 - e) * r_cash              # daily-rebalanced mix
    return np.cumprod(1 + d)

def cppi(cap: float, mult: float, rebalance_every: int = 5) -> tuple[np.ndarray, float]:
    V = 1.0; out = np.empty(len(idx)); E = 0.0; floor = None; cur_year = None; ex_sum = 0.0
    for t in range(len(idx)):
        if years[t] != cur_year:                 # annual reset of the floor
            cur_year = years[t]; floor = (1 - cap) * V
            target = max(0.0, min(V, mult * (V - floor)))
            V -= COST * abs(target - E); E = target
        # daily P&L on current exposure
        E_new = E * (1 + r_eq[t]); C_new = (V - E) * (1 + r_cash[t])
        V = E_new + C_new; E = E_new
        if t % rebalance_every == 0:
            target = max(0.0, min(V, mult * (V - floor)))
            V -= COST * abs(target - E); E = target
        ex_sum += E / V if V > 0 else 0
        out[t] = V
    return out, ex_sum / len(idx)

def trend(e_on: float) -> np.ndarray:
    """10-month SMA filter on the index, checked month-end: invest e_on in equity if above SMA, else T-bills."""
    me = eq.resample("ME").last(); sma = me.rolling(10).mean()
    signal_m = (me > sma).astype(float).shift(1)          # use last month's signal (no look-ahead)
    sig = signal_m.reindex(idx, method="ffill").fillna(0).to_numpy()
    e = e_on * sig
    turn = np.abs(np.diff(np.concatenate([[0], e])))
    d = e * r_eq + (1 - e) * r_cash - COST * turn
    return np.cumprod(1 + d)

rows = []
for cap in (0.05, 0.10, 0.15):
    # best static mix that keeps every calendar year (1985-2025) within the cap
    best = None
    for e in np.round(np.arange(0, 1.0001, 0.01), 2):
        st = stats(static(e), f"static {e:.0%} S&P / T-bills")
        if st["worst_yr"] >= -cap and (best is None or st["CAGR"] > best["CAGR"]):
            best = st; best["avg_equity"] = e
    best["cap"] = cap; rows.append(best)
    for mult in (3, 5):
        w, avg_e = cppi(cap, mult)
        st = stats(w, f"CPPI annual reset, m={mult}, weekly"); st["cap"] = cap; st["avg_equity"] = avg_e; rows.append(st)
    # trend filter scaled so worst year within cap
    bt = None
    for e in np.round(np.arange(0.05, 1.0001, 0.05), 2):
        st = stats(trend(e), f"10m-SMA trend, {e:.0%} eq when on")
        if st["worst_yr"] >= -cap and (bt is None or st["CAGR"] > bt["CAGR"]):
            bt = st; bt["avg_equity"] = e
    if bt is not None:
        bt["cap"] = cap; rows.append(bt)

df = pd.DataFrame(rows)
df["yrs_beyond_cap"] = [int((r["_yr"] < -r["cap"]).sum()) for _, r in df.iterrows()]
for c in ["CAGR", "worst_yr", "worst_12m", "maxDD", "avg_equity"]:
    df[c] = df[c].map(lambda x: f"{x:+.1%}" if c != "CAGR" and c != "avg_equity" else f"{x:.1%}")
print(f"Daily data {idx[0].date()} -> {idx[-1].date()} (S&P 500 fund VFINX + 13-week T-bills), 5 bps/turnover; calendar years 1985-2025")
print(df[["cap", "strategy", "CAGR", "worst_yr", "worst_yr_at", "yrs_beyond_cap", "worst_12m", "maxDD", "avg_equity"]].to_string(index=False))
