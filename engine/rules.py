"""
Dynamic loss-control rules (Phase B): each month-end, decide how much of the
portfolio to hold in stocks and put the rest in T-bills.

- ``floor`` (CPPI). Stock share = multiplier x (value - floor) / value, between 0
  and 100%. Under a calendar-year limit the floor is (1 - limit) x the value on
  the last 31 December, so it resets each January. Under an any-12-months limit
  it is (1 - limit) x the highest month-end value of the last 12 months. The
  floor holds as long as stocks don't fall more than 1/multiplier within one
  month.
- ``trend``. Hold a set stock share while the stock index is above its average
  of the last 10 month-ends; otherwise hold only T-bills.
- ``vol_target``. Stock share = target / volatility of the last 6 monthly stock
  returns (annualised), at most 100%.
- ``fixed``. A constant stock share (the matched baseline's shape), for menus.

One function, ``simulate``, runs a rule month by month over many return paths
at once. The walk-forward methods (``methods.Dynamic``) call the same
``exposure`` function one month at a time, so the scoreboard and the menu use
exactly the same logic (tested).

``fit`` picks a rule's setting from history the way the matched baseline does:
the largest setting whose worst loss on all history so far stayed within the
limit.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from engine.loss import CALENDAR, ROLLING, worst_many

FLOOR, TREND, VOL, FIXED = "floor", "trend", "vol_target", "fixed"
RULES = (FLOOR, TREND, VOL, FIXED)
TREND_MONTHS = 10
VOL_MONTHS = 6
WARMUP = 12          # months of history a rule needs before its first decision

# Settings tried by ``fit``, smallest (safest) first.
GRIDS = {
    FLOOR: np.round(np.arange(0.5, 10.0001, 0.25), 4),    # multiplier
    TREND: np.round(np.arange(0.01, 1.0001, 0.01), 4),     # stock share when the trend is up
    VOL: np.round(np.arange(0.005, 0.40001, 0.005), 4),    # target annual volatility
    FIXED: np.round(np.arange(0.01, 1.0001, 0.01), 4),     # stock share
}


def exposure(rule: str, param, S: np.ndarray, V: np.ndarray, reset: int,
             limit: float, definition: str) -> np.ndarray:
    """Stock share for the coming month, for each of P paths.

    S: (P, t) stock monthly returns up to now. V: (P, k) the portfolio's own
    month-end values so far, V[:, -1] = now. reset: column of V holding the
    value at the last year-end (calendar floor only). param: scalar or (P,)."""
    p = np.asarray(param, dtype=float)
    if rule == FIXED:
        return np.broadcast_to(np.clip(p, 0, 1), (S.shape[0],)).astype(float)
    if rule == TREND:
        lv = np.cumsum(np.log1p(S[:, -TREND_MONTHS:]), axis=1)
        up = lv[:, -1] > np.log(np.mean(np.exp(lv), axis=1))
        return np.where(up, np.clip(p, 0, 1), 0.0)
    if rule == VOL:
        sd = S[:, -VOL_MONTHS:].std(axis=1, ddof=1) * np.sqrt(12)
        return np.clip(p / np.maximum(sd, 1e-9), 0, 1)
    if rule == FLOOR:
        now = V[:, -1]
        if definition == CALENDAR:
            ref = V[:, reset]
        elif definition == ROLLING:
            ref = V[:, -12:].max(axis=1)
        else:
            raise ValueError(f"unknown loss definition {definition!r}")
        return np.clip(p * (now - (1 - limit) * ref) / now, 0, 1)
    raise ValueError(f"unknown rule {rule!r}; use one of {RULES}")


def simulate(rule: str, param, S: np.ndarray, C: np.ndarray, months: np.ndarray, *,
             limit: float, definition: str, cost_bps: float = 5.0,
             start: int = WARMUP) -> np.ndarray:
    """Run ``rule`` over P paths of monthly returns; return (P, T - start) net returns.

    S, C: (P, T) stock and T-bill (or other safe asset) returns. months: (T,)
    calendar month 1-12 of each column. The rule decides from column ``start``;
    earlier columns only feed its signals. Rebalanced monthly; trading costs
    ``cost_bps`` per unit traded, as in the walk-forward (none on the first buy)."""
    S = np.atleast_2d(np.asarray(S, dtype=float))
    C = np.atleast_2d(np.asarray(C, dtype=float))
    P, T = S.shape
    if start < WARMUP or start >= T:
        raise ValueError(f"start must be in [{WARMUP}, {T})")
    param = np.broadcast_to(np.asarray(param, dtype=float), (P,))
    n = T - start
    V = np.ones((P, n + 1))
    out = np.empty((P, n))
    drift = None
    reset = 0
    for i, t in enumerate(range(start, T)):
        if months[t] == 1:
            reset = i
        e = exposure(rule, param, S[:, :t], V[:, :i + 1], reset, limit, definition)
        turnover = 0.0 if drift is None else 2.0 * np.abs(e - drift)
        gross = e * S[:, t] + (1.0 - e) * C[:, t]
        r = gross - cost_bps / 1e4 * turnover
        out[:, i] = r
        drift = e * (1.0 + S[:, t]) / (1.0 + gross)
        V[:, i + 1] = V[:, i] * (1.0 + r)
    return out


def fit(rule: str, stock: pd.Series, cash: pd.Series, *, limit: float, definition: str,
        cost_bps: float = 5.0, grid=None) -> tuple[float, float]:
    """Largest setting in ``grid`` whose worst loss over this history (after the
    warm-up) stayed within the limit; the smallest setting if none did.
    Returns (setting, its worst in-sample loss)."""
    grid = np.asarray(GRIDS[rule] if grid is None else grid, dtype=float)
    idx = stock.index
    S = np.tile(stock.to_numpy(dtype=float), (len(grid), 1))
    C = np.tile(cash.to_numpy(dtype=float), (len(grid), 1))
    R = simulate(rule, grid, S, C, np.asarray(idx.month), limit=limit, definition=definition,
                 cost_bps=cost_bps)
    worst = worst_many(R, idx[WARMUP:], definition)
    ok = np.nonzero(worst >= -limit)[0]
    i = ok[-1] if len(ok) else 0
    return float(grid[i]), float(worst[i])


__all__ = ["FLOOR", "TREND", "VOL", "FIXED", "RULES", "GRIDS", "WARMUP",
           "exposure", "simulate", "fit"]
