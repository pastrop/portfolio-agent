"""
The naive optimizer from the review (review/evidence/optimizer.py), unchanged in
substance: maximise average log growth on historical monthly returns, subject
to the worst in-sample loss (calendar year or rolling 12 months) staying within
the cap. Long-only, at most ``ub`` per asset except cash. Pairwise-transfer
local search with random restarts (numpy only; no scipy in this project).

One fix relative to the review's version: random starting points used to be
renormalised after clipping, which could start (and leave) an asset above the
40% cap; the excess now goes to cash.

It is "naive" on purpose: raw historical averages, no shrinkage. It stands for
any method that fits weights to the past, which is what the old tool does by
recall. The scoreboard measures how its promises hold up out of sample.
"""

from __future__ import annotations

import numpy as np

from engine.loss import CALENDAR, ROLLING


def _rolling_min(p: np.ndarray, win: int = 12) -> float:
    c = np.concatenate([[0.0], np.cumsum(np.log1p(p))])
    return float(np.expm1((c[win:] - c[:-win]).min()))


def _calendar_min(p: np.ndarray, years: np.ndarray) -> float:
    out = np.inf
    for y in np.unique(years):
        mask = years == y
        if mask.sum() == 12:
            out = min(out, float(np.prod(1.0 + p[mask]) - 1.0))
    return out


def optimize(R: np.ndarray, cap: float, *, safe_idx: int, definition: str = ROLLING,
             years: np.ndarray | None = None, ub: float = 0.40, restarts: int = 3,
             seed: int = 0, steps: tuple = (0.05, 0.02, 0.01)) -> np.ndarray:
    T, N = R.shape
    if definition == CALENDAR and years is None:
        raise ValueError("calendar definition needs the year of each row")
    rng = np.random.default_rng(seed)
    ubv = np.full(N, ub)
    ubv[safe_idx] = 1.0                       # cash may be 100%

    def worst(w):
        p = R @ w
        return _rolling_min(p) if definition == ROLLING else _calendar_min(p, years)

    def growth(w):
        return float(np.mean(np.log1p(R @ w)))

    def feasible(w):
        return worst(w) >= -cap - 1e-12

    best_w, best_g = None, -np.inf
    for k in range(restarts):
        if k == 0:
            w = np.zeros(N)
            w[safe_idx] = 1.0
        else:
            w = rng.dirichlet(np.ones(N) * 0.7)
            w = np.minimum(w, ubv)
            w[safe_idx] += 1 - w.sum()            # excess to cash, so the start respects ub
            lam = 1.0
            while not feasible(w) and lam > 0:   # shrink toward cash until feasible
                lam -= 0.05
                w = lam * w
                w[safe_idx] += 1 - w.sum()
            if not feasible(w):
                continue
        g = growth(w)
        for step in steps:
            improved = True
            while improved:
                improved = False
                for i in range(N):
                    for j in range(N):
                        if i == j or w[i] < step - 1e-12 or w[j] + step > ubv[j] + 1e-12:
                            continue
                        w2 = w.copy()
                        w2[i] -= step
                        w2[j] += step
                        g2 = growth(w2)
                        if g2 > g + 1e-10 and feasible(w2):
                            w, g, improved = w2, g2, True
        if g > best_g:
            best_g, best_w = g, w
    assert best_w is not None and best_w.min() >= -1e-9 and abs(best_w.sum() - 1) < 1e-9
    return best_w
