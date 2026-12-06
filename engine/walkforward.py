"""
Walk-forward: re-run a method at each past decision date and stitch together
what it would have earned.

At each decision date T (a month-end) the method gets a ``View`` of data up to
T and returns weights. Those are held over the following month(s), rebalanced
back to target at every month-end, with trading costs charged on turnover.
Every return in the record was earned by a decision made without knowing what
came next. Missing data is an error, never a silent zero.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from engine.data import Data
from engine.methods import Decision, Method
from engine.spec import Spec
from engine.view import NotReady, View


class MissingData(RuntimeError):
    """A held exposure has no return for a month."""


@dataclass
class Record:
    method: Method
    spec: Spec
    returns: pd.Series                    # net of trading costs
    turnover: pd.Series                   # sum of |trade| per month, as a share of the portfolio
    decisions: dict[pd.Timestamp, Decision] = field(default_factory=dict)
    chains: dict[pd.Timestamp, dict[str, tuple[str, ...]]] = field(default_factory=dict)


def _clean(d: Decision) -> Decision:
    w = {k: float(v) for k, v in d.weights.items() if v is not None and float(v) > 1e-9}
    total = sum(w.values())
    if total <= 0 or any(v < 0 for v in w.values()):
        raise ValueError(f"bad weights {d.weights}")
    return Decision({k: v / total for k, v in w.items()}, d.note)


def run(method: Method, spec: Spec, data: Data, start, end=None) -> Record:
    """Out-of-sample record of ``method`` for holding months ``start``..``end``.
    Raises ``NotReady`` if the method can't decide at the first decision date."""
    idx = data.monthly.index
    start, end = pd.Timestamp(start), pd.Timestamp(end or data.end)
    hold = idx[(idx >= start) & (idx <= end)]
    if len(hold) == 0 or not (idx < hold[0]).any():
        raise ValueError(f"no holding months between {start.date()} and {end.date()}")
    prev = {m: idx[i - 1] for i, m in enumerate(idx) if i > 0}

    target: dict[str, float] = {}
    chains: dict[str, tuple[str, ...]] = {}
    drift: dict[str, float] = {}
    out, turns = [], []
    rec = Record(method, spec, pd.Series(dtype=float), pd.Series(dtype=float))
    for m in hold:
        T = prev[m]
        first = not target
        if first or method.schedule == "monthly" or T.month == 12:
            own = pd.Series(out, index=hold[:len(out)], dtype=float)
            d = _clean(method.decide(spec, View(data, T, own)))
            target = d.weights
            chains = {k: data.resolve(k, T) for k in target}
            for k, ch in chains.items():
                if np.isnan(data.series(ch).get(T, np.nan)):
                    msg = f"{method.name}: {k} has no data at {T:%Y-%m}"
                    if first:
                        raise NotReady(msg)
                    raise MissingData(msg)
            rec.decisions[T] = d
            rec.chains[T] = chains
        r = {k: data.series(chains[k]).get(m, np.nan) for k in target}
        gaps = [k for k, v in r.items() if np.isnan(v)]
        if gaps:
            raise MissingData(f"{method.name}: no return for {gaps} in {m:%Y-%m}")
        keys = sorted(set(target) | set(drift))        # fixed order: bit-identical reruns
        turnover = 0.0 if first else sum(abs(target.get(k, 0.0) - drift.get(k, 0.0)) for k in keys)
        gross = sum(target[k] * r[k] for k in target)
        out.append(gross - spec.cost_bps / 1e4 * turnover)
        turns.append(turnover)
        drift = {k: target[k] * (1 + r[k]) / (1 + gross) for k in target}
    rec.returns = pd.Series(out, index=hold, name=method.name)
    rec.turnover = pd.Series(turns, index=hold)
    return rec
