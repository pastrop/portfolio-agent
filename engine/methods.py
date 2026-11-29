"""
Methods: recipes that turn (spec, data up to a date) into what to hold.

Each method's ``decide(spec, view)`` sees only a ``View`` (data up to the
decision date) and returns a ``Decision``. Parameters are fixed up front or
estimated from the view at each decision, never tuned on the future.

Families:
- ``baseline``: simple rules every candidate must beat. ``StockBills`` is the
  *matched* baseline: the plainest rule calibrated to the same loss limit.
- ``candidate``: methods that could go on the user's menu (Phase B adds the
  dynamic ones; Phase A has the naive optimizer).
- ``reference``: the old tool's saved portfolios. Fixed weights chosen with
  hindsight; shown for comparison, never eligible.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd

from engine.data import CASH, REF
from engine.loss import worst_many
from engine.optimizer import optimize
from engine.spec import Spec
from engine.view import NotReady, View


@dataclass
class Decision:
    weights: dict[str, float]
    note: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Method:
    name: str
    family: str = "candidate"
    schedule: str = "annual"        # when it decides: "annual" (each December) or "monthly"

    def decide(self, spec: Spec, view: View) -> Decision:
        raise NotImplementedError

    def params(self) -> dict:
        p = asdict(self)
        for k in ("name", "family"):
            p.pop(k, None)
        return p

    def config_id(self) -> str:
        blob = json.dumps([type(self).__name__, self.params()], sort_keys=True, default=str)
        return hashlib.sha1(blob.encode()).hexdigest()[:10]


@dataclass(frozen=True)
class Fixed(Method):
    """Constant weights, rebalanced monthly."""
    weights: tuple[tuple[str, float], ...] = ()
    family: str = "baseline"

    def decide(self, spec, view):
        return Decision(dict(self.weights))


@dataclass(frozen=True)
class StockBills(Method):
    """Each December, the largest stock share whose worst loss so far (under the
    spec's definition, on all history up to now) stayed within the limit. The
    rest in T-bills. The matched baseline."""
    stock: str = "us_equity"
    min_years: int = 5
    step: float = 0.01
    family: str = "baseline"

    def decide(self, spec, view):
        R = view.returns([self.stock, CASH]).dropna()
        if len(R) < 12 * self.min_years:
            raise NotReady(f"{self.name}: under {self.min_years} years of history")
        shares = np.round(np.arange(1.0, -1e-9, -self.step), 6)
        P = np.outer(shares, R[self.stock].to_numpy()) + np.outer(1 - shares, R[CASH].to_numpy())
        worst = worst_many(P, R.index, spec.loss_definition)
        ok = np.nonzero(worst >= -spec.loss_limit)[0]
        s = float(shares[ok[0]]) if len(ok) else 0.0
        w = {self.stock: s, CASH: 1.0 - s}
        return Decision({k: v for k, v in w.items() if v > 0},
                        {"stock_share": s, "history_from": f"{R.index[0]:%Y-%m}",
                         "worst_so_far": float(worst[ok[0]]) if len(ok) else None})


@dataclass(frozen=True)
class InverseVol(Method):
    """Risk parity without leverage: weight each asset by 1 / its trailing volatility.
    ``keys`` fixes the assets; empty means the pipeline's list at each date."""
    keys: tuple[str, ...] = ()
    levels: tuple[str, ...] = ("core",)
    lookback: int = 36
    schedule: str = "monthly"
    family: str = "baseline"

    def decide(self, spec, view):
        keys = list(self.keys) or view.menu(self.levels)
        R = view.returns(keys, months=self.lookback)
        have = [k for k in keys if len(R) == self.lookback and R[k].notna().all()]
        if (self.keys and len(have) < len(keys)) or len(have) < 2:
            raise NotReady(f"{self.name}: under {self.lookback} months of history")
        inv = 1.0 / R[have].std()
        return Decision((inv / inv.sum()).to_dict())


@dataclass(frozen=True)
class EqualWeight(Method):
    """1/N across the pipeline's list (DeMiguel, Garlappi & Uppal 2009 benchmark)."""
    levels: tuple[str, ...] = ("core",)
    min_months: int = 12
    schedule: str = "monthly"
    family: str = "baseline"

    def decide(self, spec, view):
        keys = view.menu(self.levels)
        R = view.returns(keys, months=self.min_months)
        have = [k for k in keys if len(R) == self.min_months and R[k].notna().all()]
        if len(have) < 2:
            raise NotReady(f"{self.name}: too few assets with history")
        return Decision({k: 1.0 / len(have) for k in have})


@dataclass(frozen=True)
class NaiveOptimizer(Method):
    """Each December: maximise historical growth over the last ``lookback_years``,
    subject to the worst in-sample loss staying within the limit (see optimizer.py).
    Assets need the full lookback of history to be considered."""
    levels: tuple[str, ...] = ("core",)
    exclude: tuple[str, ...] = ()
    lookback_years: int = 10
    ub: float = 0.40
    restarts: int = 3
    steps: tuple[float, ...] = (0.05, 0.02, 0.01)

    def decide(self, spec, view):
        keys = view.menu(self.levels, self.exclude)
        n = 12 * self.lookback_years
        R = view.returns(keys + [CASH], months=n)
        if len(R) < n:
            raise NotReady(f"{self.name}: under {self.lookback_years} years of history")
        R = R.loc[:, R.notna().all()]
        if CASH not in R.columns or R.shape[1] < 3:
            raise NotReady(f"{self.name}: fewer than 2 assets with {self.lookback_years}y of history")
        cols = list(R.columns)
        w = optimize(R.to_numpy(), spec.loss_limit, safe_idx=cols.index(CASH),
                     definition=spec.loss_definition, years=np.asarray(R.index.year),
                     ub=self.ub, restarts=self.restarts, seed=view.as_of.year, steps=self.steps)
        p = R.to_numpy() @ w
        promised = float(np.prod(1 + p) ** (12 / len(p)) - 1)
        worst = float(worst_many(p[None, :], R.index, spec.loss_definition)[0])
        return Decision({c: float(x) for c, x in zip(cols, w) if x > 1e-9},
                        {"promised_cagr": promised, "in_sample_worst": worst,
                         "candidates": len(cols) - 1, "skipped_short_history": len(keys) + 1 - len(cols)})


@dataclass(frozen=True)
class Reference(Method):
    """A saved output of the old tool: fixed weights, rebalanced monthly."""
    holdings: tuple[tuple[str, float], ...] = ()
    made: str = ""
    cap: float = 0.0
    claimed_return: float | None = None
    claimed_max_dd: float | None = None
    family: str = "reference"

    def decide(self, spec, view):
        w = pd.Series({REF + t: float(x) for t, x in self.holdings})
        return Decision((w / w.sum()).to_dict())
