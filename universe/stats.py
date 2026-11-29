"""
Statistics for the fund-universe pipeline.  Pure numpy/pandas, no I/O.

  * ``weekly_returns``      Friday-close returns over a window, gap-checked.
  * ``copy_distance``       scale-free "is this the same thing?" distance.
  * ``near_copy_clusters``  complete-linkage clusters at distance <= 1: every
                            pair in a cluster moves together (correlation >=
                            ``min_corr``) at a similar volatility (ratio <=
                            ``max_vol_ratio``).  Complete linkage means no
                            chaining: A~B and B~C does not put A with C unless
                            A~C too.
  * ``nnls`` / ``span_fit`` long-only, unlevered least squares: how much of
                            a fund's weekly movement the kept funds can
                            reproduce.
  * ``select_distinct``     walk candidates in priority order; keep one only
                            if the funds already kept can't reproduce it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

WEEKS_PER_YEAR = 52


# ---------------------------------------------------------------------------
# Returns
# ---------------------------------------------------------------------------
def weekly_returns(adj: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp,
                   max_gap_frac: float = 0.05) -> pd.DataFrame:
    """Weekly (Friday close) simple returns for weeks ending in (start, end].

    A fund is kept only if it has a price in the week ending at or just
    before ``start`` (so the whole window is its own history) and is missing
    at most ``max_gap_frac`` of the weekly closes.  Isolated gaps are
    forward-filled, which books the move in the following week.
    """
    px = adj.loc[(adj.index > start - pd.Timedelta(days=14)) & (adj.index <= end)]
    wk = px.resample("W-FRI").last()
    wk = wk.loc[wk.index <= end]
    first = wk.loc[wk.index <= start]
    if first.empty:
        raise ValueError(f"no weekly price on or before window start {start.date()}")
    base = first.iloc[-1]
    body = wk.loc[wk.index > start]
    gap_frac = body.isna().mean()
    keep = base.notna() & (gap_frac <= max_gap_frac)
    wk = pd.concat([base.to_frame().T, body])[keep[keep].index]
    wk = wk.ffill()
    rets = (wk / wk.shift(1) - 1.0).iloc[1:]
    return rets.astype("float64")


def annual_vol(r: np.ndarray) -> np.ndarray:
    return np.std(r, axis=0, ddof=1) * np.sqrt(WEEKS_PER_YEAR)


# ---------------------------------------------------------------------------
# Near-copies
# ---------------------------------------------------------------------------
def copy_distance(r: np.ndarray, min_corr: float, max_vol_ratio: float) -> np.ndarray:
    """Pairwise distance, <= 1 exactly when corr >= min_corr AND the vol
    ratio is <= max_vol_ratio.  ``r`` is (weeks x funds)."""
    c = np.corrcoef(r, rowvar=False)
    logv = np.log(annual_vol(r))
    d_corr = (1.0 - c) / (1.0 - min_corr)
    d_vol = np.abs(logv[:, None] - logv[None, :]) / np.log(max_vol_ratio)
    d = np.maximum(d_corr, d_vol)
    np.fill_diagonal(d, 0.0)
    return d


def _components(adj: np.ndarray) -> list[list[int]]:
    n = len(adj)
    seen = np.zeros(n, bool)
    comps: list[list[int]] = []
    for s in range(n):
        if seen[s]:
            continue
        stack, comp = [s], []
        seen[s] = True
        while stack:
            i = stack.pop()
            comp.append(i)
            for j in np.flatnonzero(adj[i] & ~seen):
                seen[j] = True
                stack.append(int(j))
        comps.append(sorted(comp))
    return comps


def _complete_linkage(d: np.ndarray, threshold: float) -> list[list[int]]:
    m = len(d)
    clusters: list[list[int]] = [[i] for i in range(m)]
    dist = d.astype(float).copy()
    np.fill_diagonal(dist, np.inf)
    while True:
        k = int(np.argmin(dist))
        i, j = divmod(k, m)
        if not np.isfinite(dist[i, j]) or dist[i, j] > threshold:
            break
        i, j = min(i, j), max(i, j)
        clusters[i].extend(clusters[j])
        clusters[j] = []
        row = np.maximum(dist[i], dist[j])     # complete linkage = max
        dist[i, :] = row
        dist[:, i] = row
        dist[i, i] = np.inf
        dist[j, :] = np.inf
        dist[:, j] = np.inf
    return [sorted(c) for c in clusters if c]


def near_copy_clusters(d: np.ndarray, threshold: float = 1.0) -> list[list[int]]:
    """Complete-linkage clusters with every within-cluster pair <= threshold.

    Pairs above the threshold can never share a cluster, so the work splits
    into connected components of the "<= threshold" graph, which are small.
    Deterministic: ties break on the lowest index.
    """
    adj = d <= threshold
    np.fill_diagonal(adj, False)
    out: list[list[int]] = []
    for comp in _components(adj):
        if len(comp) == 1:
            out.append(comp)
            continue
        sub = d[np.ix_(comp, comp)]
        out.extend([comp[i] for i in c] for c in _complete_linkage(sub, threshold))
    return sorted(out, key=lambda c: c[0])


# ---------------------------------------------------------------------------
# Spanning
# ---------------------------------------------------------------------------
def nnls(a: np.ndarray, b: np.ndarray, tol: float = 1e-12,
         max_iter: int | None = None) -> np.ndarray:
    """min ||a x - b||  s.t.  x >= 0   (Lawson & Hanson active-set method)."""
    m, n = a.shape
    max_iter = max_iter or 30 * n + 30
    passive = np.zeros(n, bool)
    x = np.zeros(n)
    w = a.T @ (b - a @ x)
    it = 0
    while (~passive).any() and np.max(np.where(passive, -np.inf, w)) > tol:
        j = int(np.argmax(np.where(passive, -np.inf, w)))
        passive[j] = True
        while True:
            it += 1
            if it > max_iter:
                return x
            s = np.zeros(n)
            s[passive] = np.linalg.lstsq(a[:, passive], b, rcond=None)[0]
            if np.all(s[passive] > tol):
                break
            bad = passive & (s <= tol)
            alpha = np.min(x[bad] / (x[bad] - s[bad]))
            x = x + alpha * (s - x)
            passive &= x > tol
            x[~passive] = 0.0
        x = s
        w = a.T @ (b - a @ x)
    return x


@dataclass
class SpanFit:
    weights: np.ndarray            # long-only weights on the basis columns
    r2: float                      # share of weekly variance reproduced
    resid_vol: float               # annualised vol of what's left over


def span_fit(y: np.ndarray, basis: np.ndarray,
             max_total_weight: float | None = 1.0) -> SpanFit:
    """Long-only, unlevered fit of fund ``y`` (weeks,) on ``basis`` (weeks x k).

    Series are demeaned, so the fit is about co-movement, not average return,
    and needs no intercept; whatever the weights leave over sits in cash,
    which adds no variance.  ``max_total_weight`` caps the weights' sum (1.0 =
    no borrowing): a scaled-down copy is reproducible (IEI ~ 0.6 x IEF + cash)
    but a scaled-up one is not (TLT is not 2.3 x a core bond fund unless you
    borrow).  ``None`` drops the cap.
    """
    yc = y - y.mean()
    if basis.size == 0:
        return SpanFit(np.zeros(0), 0.0, float(np.std(yc, ddof=1) * np.sqrt(WEEKS_PER_YEAR)))
    xc = basis - basis.mean(axis=0)
    w = nnls(xc, yc)
    if max_total_weight is not None and w.sum() > max_total_weight + 1e-9:
        # The cap binds, so at the optimum sum(w) == cap.  Enforce it with a
        # heavily weighted extra row (standard sum-to-one NNLS trick).
        big = 1e3 * float(np.sqrt((xc ** 2).sum(axis=0)).max() + 1e-12)
        a = np.vstack([xc, np.full((1, xc.shape[1]), big)])
        w = nnls(a, np.append(yc, big * max_total_weight))
    resid = yc - xc @ w
    tss = float(yc @ yc)
    r2 = 1.0 - float(resid @ resid) / tss if tss > 0 else 1.0
    return SpanFit(w, r2, float(np.std(resid, ddof=1) * np.sqrt(WEEKS_PER_YEAR)))


def oos_span_fit(y: np.ndarray, basis: np.ndarray,
                 max_total_weight: float | None = 1.0) -> SpanFit:
    """``span_fit`` scored out of sample: fit on alternate weeks, score on the
    weeks in between, both ways round.  Weights shown are the full-sample fit."""
    weeks = len(y)
    odd = np.arange(weeks) % 2 == 1
    ssr = sst = 0.0
    for fit_rows, score_rows in ((~odd, odd), (odd, ~odd)):
        y_score = y[score_rows] - y[fit_rows].mean()
        pred = np.zeros(int(score_rows.sum()))
        if basis.size:
            w = span_fit(y[fit_rows], basis[fit_rows], max_total_weight).weights
            pred = (basis[score_rows] - basis[fit_rows].mean(axis=0)) @ w
        ssr += float(np.sum((y_score - pred) ** 2))
        sst += float(np.sum(y_score ** 2))
    full = span_fit(y, basis, max_total_weight)
    return SpanFit(full.weights, 1.0 - ssr / sst if sst > 0 else 1.0,
                   float(np.sqrt(ssr / (weeks - 1)) * np.sqrt(WEEKS_PER_YEAR)))


@dataclass
class SpanDecision:
    index: int
    kept: bool
    r2: float                      # vs the funds it was judged against
    resid_vol: float
    explained_by: list[tuple[int, float]] = field(default_factory=list)
    stage: int = 0


def select_distinct(r: np.ndarray, stages: list[list[int]], *, max_r2: float | list[float],
                    min_resid_vol: float, max_total_weight: float | None = 1.0,
                    max_regressors: int | None = 12,
                    fixed: tuple[int, ...] = ()) -> dict[int, SpanDecision]:
    """Pick columns of ``r`` that the others can't reproduce, stage by stage.

    ``fixed`` columns (cash) are kept and never used as regressors: demeaned
    T-bill returns are noise.  Walk each stage in the given order (most
    important first) and keep a column unless the columns kept so far
    reproduce it: R^2 > ``max_r2`` (one value, or one per stage) or what is
    left over has vol < ``min_resid_vol``.  Order matters on purpose: a broad fund judged first
    stays and the narrow funds that mostly repeat it go.  (A backward pass
    that dropped any fund the later ones reproduce was tried and rejected:
    it threw out broad funds such as AGG, VTV and small-cap VB in favour of
    combinations of narrower ones.)

    R^2 and the left-over volatility are measured OUT OF SAMPLE: fit on
    alternate weeks, score on the weeks in between, both ways round.  With
    ~156 weekly observations an in-sample fit on many kept funds "explains"
    noise (150 regressors: ordinary least squares R^2 0.97 on pure noise,
    long-only 0.48).  Each fit also uses only the ``max_regressors`` kept
    columns most correlated with the candidate, chosen on the fitting weeks;
    replicating weights concentrate on a few close relatives anyway.  The
    ``explained_by`` weights shown are a full-sample fit, for reading only.

    Earlier stages are never revisited, so the lists are nested: stage 1's
    kept set is a subset of stages 1-2's.
    """
    kept: list[int] = list(fixed)
    out: dict[int, SpanDecision] = {i: SpanDecision(i, True, 0.0, 0.0) for i in fixed}
    r2_caps = list(max_r2) if isinstance(max_r2, (list, tuple)) else [max_r2] * len(stages)
    weeks = r.shape[0]
    odd = np.arange(weeks) % 2 == 1
    folds = [(~odd, odd), (odd, ~odd)]                        # (fit on, score on)
    corr_all = np.nan_to_num(np.corrcoef(r, rowvar=False), nan=0.0)
    corr_fit = [np.nan_to_num(np.corrcoef(r[f], rowvar=False), nan=0.0) for f, _ in folds]

    def closest(idx: int, cands: list[int], c: np.ndarray) -> list[int]:
        if max_regressors is None or len(cands) <= max_regressors:
            return cands
        return sorted(cands, key=lambda j: (-c[idx, j], j))[:max_regressors]

    def judge(idx: int, against: list[int], cap: float) -> tuple[SpanFit, bool, list[tuple[int, float]]]:
        cands = [j for j in against if j != idx and j not in fixed]
        ssr = sst = 0.0
        for (fit_rows, score_rows), c in zip(folds, corr_fit):
            y_fit = r[fit_rows, idx]
            y_score = r[score_rows, idx] - y_fit.mean()
            basis = closest(idx, cands, c)
            pred = np.zeros(int(score_rows.sum()))
            if basis:
                x_fit = r[np.ix_(fit_rows, basis)]
                w = span_fit(y_fit, x_fit, max_total_weight).weights
                pred = (r[np.ix_(score_rows, basis)] - x_fit.mean(axis=0)) @ w
            ssr += float(np.sum((y_score - pred) ** 2))
            sst += float(np.sum(y_score ** 2))
        r2 = 1.0 - ssr / sst if sst > 0 else 1.0
        resid_vol = float(np.sqrt(ssr / (weeks - 1)) * np.sqrt(WEEKS_PER_YEAR))
        basis = closest(idx, cands, corr_all)
        shown = span_fit(r[:, idx], r[:, basis], max_total_weight).weights if basis else []
        expl = sorted(((basis[k], float(w)) for k, w in enumerate(shown) if w > 0.05),
                      key=lambda t: -t[1])
        fit = SpanFit(np.asarray(shown), r2, resid_vol)
        return fit, (r2 <= cap and resid_vol >= min_resid_vol), expl

    for s, stage in enumerate(stages, start=1):
        for idx in stage:
            if idx in out:
                continue
            fit, distinct, expl = judge(idx, kept, r2_caps[s - 1])
            if distinct:
                kept.append(idx)
            out[idx] = SpanDecision(idx, distinct, fit.r2, fit.resid_vol, expl, stage=s)
    return out
