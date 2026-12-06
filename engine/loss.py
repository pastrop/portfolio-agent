"""
The loss limit, defined explicitly and checked on every window.

Two definitions of "annual loss", both on month-end values:

- ``calendar_year``: January to December. A year counts once all 12 months
  are in the record; the year in progress is reported separately.
- ``rolling_12m``: every 12-month window ending at any month-end. Stricter:
  a fall from March to March counts even if both calendar years end fine.

A window with a missing month is *unverifiable*. It is counted and reported,
never dropped silently. (The old tool's loss check skipped 2008 for 87% data
coverage and called the result compliant.)
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

CALENDAR = "calendar_year"
ROLLING = "rolling_12m"
DEFINITIONS = (CALENDAR, ROLLING)


def calendar_years(r: pd.Series) -> pd.DataFrame:
    """One row per calendar year in the record: return, months, complete, verifiable."""
    g = r.groupby(r.index.year)
    out = pd.DataFrame({
        "ret": g.apply(lambda x: float(np.prod(1.0 + x.dropna().to_numpy()) - 1.0)),
        "months": g.size(),
        "missing": g.apply(lambda x: int(x.isna().sum())),
    })
    out["complete"] = out["months"] == 12
    out["verifiable"] = out["complete"] & (out["missing"] == 0)
    return out


def rolling_windows(r: pd.Series, months: int = 12) -> pd.DataFrame:
    """Every ``months``-long window ending at a month-end: return and verifiability."""
    if len(r) < months:
        return pd.DataFrame(columns=["ret", "verifiable"])
    v = r.to_numpy(dtype="float64")
    ok = ~np.isnan(v)
    lg = np.where(ok, np.log1p(np.where(ok, v, 0.0)), 0.0)
    c = np.concatenate([[0.0], np.cumsum(lg)])
    k = np.concatenate([[0], np.cumsum(~ok)])
    ret = np.expm1(c[months:] - c[:-months])
    verifiable = (k[months:] - k[:-months]) == 0
    return pd.DataFrame({"ret": ret, "verifiable": verifiable}, index=r.index[months - 1:])


@dataclass
class LossCheck:
    definition: str
    limit: float
    windows: int                    # verifiable windows checked
    breaches: int                   # of those, how many lost more than the limit
    unverifiable: int               # windows with a missing month (not dropped: reported)
    worst: float
    worst_at: str
    breached_at: list[str] = field(default_factory=list)
    in_progress: tuple[str, float] | None = None   # calendar year not yet finished

    @property
    def breach_rate(self) -> float:
        return self.breaches / self.windows if self.windows else float("nan")

    def summary(self) -> str:
        return f"{self.breaches} of {self.windows}"


def check(r: pd.Series, limit: float, definition: str) -> LossCheck:
    """Check a monthly return record against a loss limit (``limit`` = 0.05 for 5%)."""
    if definition == CALENDAR:
        y = calendar_years(r)
        full = y[y["verifiable"]]
        unver = int((y["complete"] & ~y["verifiable"]).sum())
        last = y.index.max() if len(y) else None
        progress = None
        if last is not None and not y.loc[last, "complete"] and r.index.max().month != 12:
            progress = (f"{last} to {r.index.max():%b}", float(y.loc[last, "ret"]))
        if full.empty:
            return LossCheck(definition, limit, 0, 0, unver, float("nan"), "", [], progress)
        bad = full[full["ret"] < -limit]
        return LossCheck(definition, limit, len(full), len(bad), unver,
                         float(full["ret"].min()), str(full["ret"].idxmin()),
                         [str(i) for i in bad.index], progress)
    if definition == ROLLING:
        w = rolling_windows(r, 12)
        ok = w[w["verifiable"]]
        unver = int((~w["verifiable"]).sum())
        if ok.empty:
            return LossCheck(definition, limit, 0, 0, unver, float("nan"), "")
        bad = ok[ok["ret"] < -limit]
        return LossCheck(definition, limit, len(ok), len(bad), unver,
                         float(ok["ret"].min()), f"12m to {ok['ret'].idxmin():%Y-%m}",
                         [f"{i:%Y-%m}" for i in bad.index])
    raise ValueError(f"unknown loss definition {definition!r}; use one of {DEFINITIONS}")


def worst_many(P: np.ndarray, index: pd.DatetimeIndex, definition: str) -> np.ndarray:
    """Worst window return for each row of ``P`` (k candidate portfolios x T months,
    no missing values) under a loss definition. Vectorised for calibration loops."""
    L = np.log1p(P)
    if definition == ROLLING:
        c = np.concatenate([np.zeros((P.shape[0], 1)), np.cumsum(L, axis=1)], axis=1)
        return np.expm1((c[:, 12:] - c[:, :-12]).min(axis=1))
    if definition == CALENDAR:
        years = np.asarray(index.year)
        out = np.full(P.shape[0], np.inf)
        for y in np.unique(years):
            m = years == y
            if m.sum() == 12:
                out = np.minimum(out, np.expm1(L[:, m].sum(axis=1)))
        return out
    raise ValueError(f"unknown loss definition {definition!r}")


def max_drawdown(r: pd.Series) -> float:
    w = (1.0 + r.fillna(0.0)).cumprod()
    return float((w / w.cummax() - 1.0).min())
