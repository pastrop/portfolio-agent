"""Shared helpers: spliced long-history monthly returns + portfolio metrics."""
from __future__ import annotations
import os
import numpy as np
import pandas as pd

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "prices.pkl")

# actual ticker -> ordered fallback chain (oldest data last).  A holding's
# return series = its own returns where it exists, else the next proxy's.
SPLICE = {
    "VTI": ["VTI", "VTSMX", "VFINX"], "VOO": ["VOO", "SPY", "VFINX"], "SPY": ["SPY", "VFINX"],
    "IVV": ["SPY", "VFINX"], "VTV": ["VTV", "VFINX"], "USMV": ["USMV", "VIG", "VFINX"],
    "SCHD": ["SCHD", "VIG", "VFINX"], "VIG": ["VIG", "VFINX"], "IJR": ["IJR"], "IWM": ["IWM"],
    "VNQ": ["VNQ"], "VEA": ["VEA", "EFA", "VGTSX"], "IEFA": ["IEFA", "EFA", "VGTSX"],
    "EFA": ["EFA", "VGTSX"], "VWO": ["VWO", "EEM", "VEIEX"], "IEMG": ["IEMG", "EEM", "VEIEX"],
    "EEM": ["EEM", "VEIEX"], "GLD": ["GLD", "GC=F"], "IAU": ["IAU", "GLD", "GC=F"],
    "DBMF": ["DBMF", "RYMFX"], "KMLM": ["KMLM", "RYMFX"], "DBC": ["DBC"], "PDBC": ["PDBC", "DBC"],
    "IEF": ["IEF", "VFITX"], "TLT": ["TLT", "VUSTX"], "IEI": ["IEI", "IEF", "VFITX"],
    "VGIT": ["VGIT", "IEF", "VFITX"], "AGG": ["AGG", "VBMFX"], "BND": ["BND", "AGG", "VBMFX"],
    "VCIT": ["VCIT", "LQD"], "LQD": ["LQD"], "HYG": ["HYG"], "TIP": ["TIP", "VIPSX"],
    "SCHP": ["SCHP", "TIP", "VIPSX"], "VTIP": ["VTIP", "TIP", "VIPSX"], "TIPX": ["TIPX", "TIP", "VIPSX"],
    "SGOV": ["SGOV", "BIL", "^IRX"], "BIL": ["BIL", "^IRX"], "SHV": ["SHV", "^IRX"], "SHY": ["SHY"],
    "CASH": ["^IRX"], "QQQ": ["QQQ"],
}
OPTION_TOKENS = ("PUT", "CALL", "COLLAR", "SPREAD", "OVERLAY")


def load_prices() -> pd.DataFrame:
    return pd.read_pickle(DATA)


def monthly_returns(px: pd.DataFrame) -> pd.DataFrame:
    """Month-end total returns for every raw ticker; ^IRX converted to a T-bill return."""
    m = px.drop(columns=["^IRX", "^VIX"], errors="ignore").resample("ME").last().pct_change()
    irx = px["^IRX"].resample("ME").mean() / 100.0 / 12.0
    m["^IRX"] = irx
    return m


def spliced(ticker: str, mret: pd.DataFrame) -> pd.Series:
    t = ticker.upper()
    if any(tok in t for tok in OPTION_TOKENS):
        chain = ["^IRX"]          # option pseudo-tickers: modeled as cash (no hedge credit)
    else:
        chain = SPLICE.get(t, [t])
    out = pd.Series(np.nan, index=mret.index)
    for c in chain:
        if c in mret.columns:
            out = out.fillna(mret[c])
    return out


def book_returns(alloc: dict, mret: pd.DataFrame, start=None, end=None) -> pd.Series:
    """Monthly-rebalanced portfolio return series (weights renormalized to 1)."""
    w = pd.Series({k: float(v) for k, v in alloc.items() if float(v) > 0})
    w = w / w.sum()
    cols = {t: spliced(t, mret) for t in w.index}
    df = pd.DataFrame(cols)
    if start: df = df.loc[start:]
    if end: df = df.loc[:end]
    df = df.dropna()
    return (df * w).sum(axis=1)


def metrics(r: pd.Series, rf: pd.Series | None = None) -> dict:
    r = r.dropna()
    n = len(r)
    wealth = (1 + r).cumprod()
    cagr = wealth.iloc[-1] ** (12 / n) - 1
    vol = r.std() * np.sqrt(12)
    cal = (1 + r).groupby(r.index.year).prod() - 1
    # only full calendar years
    counts = r.groupby(r.index.year).size()
    cal = cal[counts == 12]
    roll12 = (1 + r).rolling(12).apply(np.prod, raw=True) - 1
    mdd = (wealth / wealth.cummax() - 1).min()
    out = {
        "start": str(r.index[0].date()), "end": str(r.index[-1].date()), "months": n,
        "cagr": cagr, "vol": vol, "worst_cal_year": cal.min(), "worst_cal_year_at": int(cal.idxmin()),
        "worst_roll12": roll12.min(), "worst_roll12_end": str(roll12.idxmin().date()), "max_dd": mdd,
        "cal_years": cal,
    }
    if rf is not None:
        ex = (r - rf.reindex(r.index)).dropna()
        out["sharpe"] = ex.mean() / ex.std() * np.sqrt(12)
    return out
