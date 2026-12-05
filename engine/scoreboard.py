"""
The scoreboard: every method, walk-forward, against the baselines.

Two boards, because history runs out at different dates:
- ``long``   (from 1990): methods that need only US stocks, US bonds and T-bills
- ``recent`` (from 2008): everything, including methods that use the fund-
  universe pipeline's lists (the first is as of 2007-12-31) and the old
  tool's saved portfolios

Verdict for a candidate, per spec: **eligible** only if its out-of-sample
breach rate is within the spec's tolerance AND it beat the matched baseline
(stocks + T-bills calibrated to the same limit) with no more breaches.

Every method configuration run is appended to a trial log, so a winner picked
from many variants can be judged against how many were tried.
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

from engine import walkforward
from engine.books import books_for
from engine.data import CASH, CASH_CHAIN, Data
from engine.loss import CALENDAR, DEFINITIONS, ROLLING, check, max_drawdown
from engine import rules
from engine.methods import Dynamic, EqualWeight, Fixed, InverseVol, Method, NaiveOptimizer, StockBills
from engine.spec import Spec
from engine.view import NotReady

BOARDS = {"long": pd.Timestamp("1990-01-31"), "recent": pd.Timestamp("2008-01-31")}
LIMITS = (0.05, 0.10, 0.15)
MATCHED = "Stocks + T-bills at the limit"


def specs(limits=LIMITS) -> list[Spec]:
    return [Spec(x, d) for x in limits for d in DEFINITIONS]


def methods_for(spec: Spec) -> list[Method]:
    return [
        Fixed("T-bills", weights=((CASH, 1.0),)),
        Fixed("60/40 stocks/bonds", weights=(("us_equity", .6), ("us_bond_core", .4))),
        Fixed("40/60 stocks/bonds", weights=(("us_equity", .4), ("us_bond_core", .6))),
        InverseVol("Risk parity, stocks/bonds", keys=("us_equity", "us_bond_core")),
        InverseVol("Risk parity, core list"),
        EqualWeight("Equal weight, core list"),
        StockBills(MATCHED),
        NaiveOptimizer("Optimizer, core list, 10y history"),
        NaiveOptimizer("Optimizer, core list, 5y history", lookback_years=5),
        NaiveOptimizer("Optimizer, core list, 10y, no managed futures",
                       exclude=("managed_futures",)),
        NaiveOptimizer("Optimizer, core + extended, 10y", levels=("core", "extended")),
        Dynamic("Floor rule (CPPI), multiplier 5", rule=rules.FLOOR, param=5.0),
        Dynamic("Floor rule (CPPI) at the limit", rule=rules.FLOOR),
        Dynamic("Trend filter (10 months) at the limit", rule=rules.TREND),
        Dynamic("Volatility target at the limit", rule=rules.VOL),
        *books_for(spec.loss_limit),
    ]


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
def score(rec: walkforward.Record, data: Data) -> dict:
    r = rec.returns
    n = len(r)
    cash = data.series(CASH_CHAIN).reindex(r.index)
    ex = r - cash
    checks = {d: check(r, rec.spec.loss_limit, d) for d in DEFINITIONS}
    weights = [d.weights for d in rec.decisions.values()]
    notes = [d.note for d in rec.decisions.values()]
    promised = [x["promised_cagr"] for x in notes if "promised_cagr" in x]
    m = rec.method
    row = {
        "method": m.name, "family": m.family, "config_id": m.config_id(),
        "params": m.params(),
        "start": f"{r.index[0]:%Y-%m}", "end": f"{r.index[-1]:%Y-%m}", "months": n,
        "cagr": float((1 + r).prod() ** (12 / n) - 1),
        "vol": float(r.std() * np.sqrt(12)),
        "sharpe": float(ex.mean() / ex.std() * np.sqrt(12)) if ex.std() > 0 else float("nan"),
        "max_dd": max_drawdown(r),
        "turnover_per_year": float(rec.turnover.sum() / (n / 12)),
        "avg_holdings": float(np.mean([sum(v > 0.005 for v in w.values()) for w in weights])),
        "avg_cash": float(np.mean([w.get(CASH, 0.0) for w in weights])),
        "decisions": len(weights),
        "promised_cagr": float(np.mean(promised)) if promised else None,
        "loss": {d: asdict(c) | {"breach_rate": c.breach_rate} for d, c in checks.items()},
        "last_weights": {k: round(v, 4) for k, v in sorted(weights[-1].items(), key=lambda x: -x[1])},
    }
    if m.family == "reference":
        made_month = pd.Timestamp(m.made) + pd.offsets.MonthEnd(0)
        live = r.loc[made_month + pd.Timedelta(days=1):]          # full months after it was made
        row["reference"] = {"made": m.made, "cap": m.cap, "claimed_return": m.claimed_return,
                            "claimed_max_dd": m.claimed_max_dd,
                            "live_months": len(live),
                            "live_return": float((1 + live).prod() - 1) if len(live) else None}
    return row


def wilson(k: int, n: int, z: float = 1.645) -> tuple[float, float]:
    """90% interval for a breach probability seen k times in n independent years."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def verdicts(rows: list[dict], spec: Spec) -> None:
    """Annotate rows in place with the eligibility verdict for ``spec``."""
    d = spec.loss_definition
    base = next((r for r in rows if r["method"] == MATCHED), None)
    for r in rows:
        lc = r["loss"][d]
        within = lc["windows"] > 0 and lc["breach_rate"] <= spec.breach_tolerance + 1e-12
        r["within_tolerance"] = bool(within)
        if r["family"] == "reference":
            r["verdict"] = "reference (picked with hindsight)"
            continue
        if base is None:
            r["verdict"] = "no matched baseline on this board"
            continue
        if r is base:
            r["verdict"] = "matched baseline"
            continue
        reasons = []
        if not within:
            reasons.append("too many breaches")
        if r["cagr"] <= base["cagr"]:
            reasons.append("lower return than matched baseline")
        if lc["breaches"] > base["loss"][d]["breaches"]:
            reasons.append("more breaches than matched baseline")
        r["verdict"] = "eligible" if not reasons else "not eligible: " + "; ".join(reasons)


# ---------------------------------------------------------------------------
# Running and logging
# ---------------------------------------------------------------------------
def _code_version() -> str:
    try:
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "engine"],
                               capture_output=True, text=True, check=True).stdout.strip()
        return rev + ("+dirty" if dirty else "")
    except Exception:
        return "unknown"


def run(data: Data, spec_list: list[Spec] | None = None, boards: dict | None = None,
        log_path: Path | None = None, progress=None) -> dict:
    spec_list = spec_list or specs()
    boards = boards or BOARDS
    result = {"generated_at": dt.datetime.now().isoformat(timespec="seconds"),
              "code": _code_version(), "snapshot": data.snapshot, "data": data.info,
              "end": f"{data.end:%Y-%m}", "boards": {}}
    log = []
    for bname, start in boards.items():
        result["boards"][bname] = {"start": f"{start:%Y-%m}", "specs": {}}
        for spec in spec_list:
            rows, skipped = [], []
            for m in methods_for(spec):
                try:
                    rec = walkforward.run(m, spec, data, start)
                except NotReady as exc:
                    skipped.append({"method": m.name, "family": m.family, "why": str(exc)})
                    continue
                rows.append(score(rec, data))
                if progress:
                    progress(f"{bname} {spec.key} {m.name}: {rows[-1]['cagr']:.1%}")
            verdicts(rows, spec)
            result["boards"][bname]["specs"][spec.key] = {
                "spec": asdict(spec), "label": spec.label, "rows": rows, "skipped": skipped}
            log += [{"logged_at": result["generated_at"], "code": result["code"],
                     "snapshot": data.snapshot, "board": bname, "start": f"{start:%Y-%m}",
                     "end": result["end"], "spec": asdict(spec), "method": r["method"],
                     "family": r["family"], "config_id": r["config_id"], "params": r["params"],
                     "cagr": r["cagr"], "breaches": r["loss"][spec.loss_definition]["breaches"],
                     "windows": r["loss"][spec.loss_definition]["windows"],
                     "verdict": r["verdict"]} for r in rows]
    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a") as f:
            for row in log:
                f.write(json.dumps(jsonable(row), default=str, allow_nan=False) + "\n")
    return jsonable(result)


def jsonable(x):
    """Undefined numbers (e.g. the Sharpe ratio of T-bills over T-bills) -> None,
    so outputs are strict JSON and two runs compare equal."""
    if isinstance(x, dict):
        return {k: jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, float) and not np.isfinite(x):
        return None
    return x


def trial_counts(log_path: Path) -> pd.DataFrame:
    """Distinct configurations ever run per method family and spec, from the log."""
    if not log_path.exists():
        return pd.DataFrame()
    rows = [json.loads(x) for x in log_path.read_text().splitlines() if x.strip()]
    df = pd.DataFrame(rows)
    df["spec"] = df["spec"].map(lambda s: f"{round(s['loss_limit'] * 100)}% "
                                + ("calendar" if s["loss_definition"] == CALENDAR else "12m"))
    return (df.groupby(["family", "spec"])["config_id"].nunique()
              .rename("configs").reset_index())


__all__ = ["BOARDS", "LIMITS", "MATCHED", "specs", "methods_for", "score", "verdicts", "run",
           "trial_counts", "CALENDAR", "ROLLING"]
