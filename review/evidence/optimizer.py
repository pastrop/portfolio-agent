"""Tiny numpy-only optimizer: maximize geometric growth s.t. worst 12-month loss <= cap.
Pairwise-transfer local search with random restarts (no scipy available)."""
from __future__ import annotations
import numpy as np

def _windows_min(p: np.ndarray, win: int = 12) -> float:
    lp = np.log1p(p)
    c = np.concatenate([[0.0], np.cumsum(lp)])
    s = c[win:] - c[:-win]
    return float(np.expm1(s.min()))

def _calendar_min(p: np.ndarray, years: np.ndarray) -> float:
    out = np.inf
    for y in np.unique(years):
        mask = years == y
        if mask.sum() == 12:
            out = min(out, float(np.prod(1 + p[mask]) - 1))
    return out

def optimize(R: np.ndarray, cap: float, *, ub: float = 0.40, safe_idx: int, rule: str = "roll12",
             years: np.ndarray | None = None, restarts: int = 12, seed: int = 0,
             steps: tuple = (0.10, 0.05, 0.02, 0.01, 0.005)) -> np.ndarray:
    T, N = R.shape
    rng = np.random.default_rng(seed)
    ubv = np.full(N, ub); ubv[safe_idx] = 1.0   # cash may be 100%
    def risk(w):
        p = R @ w
        return _windows_min(p) if rule == "roll12" else _calendar_min(p, years)
    def growth(w):
        return float(np.mean(np.log1p(R @ w)))
    def feasible(w):
        return risk(w) >= -cap - 1e-12
    best_w, best_g = None, -np.inf
    for k in range(restarts):
        if k == 0:
            w = np.zeros(N); w[safe_idx] = 1.0
        else:
            w = rng.dirichlet(np.ones(N) * 0.7)
            w = np.minimum(w, ubv); w = w / w.sum()
            lam = 1.0
            while not feasible(w) and lam > 0:   # shrink toward cash until feasible
                lam -= 0.05
                w = lam * w; w[safe_idx] += 1 - w.sum()
            if not feasible(w):
                continue
        g = growth(w)
        for step in steps:
            improved = True
            while improved:
                improved = False
                for i in range(N):
                    for j in range(N):
                        if i == j or w[i] < step - 1e-12 or w[j] + step > ubv[j] + 1e-12: continue
                        w2 = w.copy(); w2[i] -= step; w2[j] += step
                        g2 = growth(w2)
                        if g2 > g + 1e-10 and feasible(w2):
                            w, g, improved = w2, g2, True
        if g > best_g:
            best_g, best_w = g, w
    assert best_w.min() >= -1e-9 and abs(best_w.sum() - 1) < 1e-9, best_w
    return best_w
