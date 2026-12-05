"""
The menu (Phase B, review item 4): the loss limit stated as a chance, and what
each extra point of that chance buys.

For each rule and setting, the chance of losing more than the limit in a year
is estimated by resampling history (a block bootstrap, the same method and
settings as the what-if tool's ``risk.py``: 6-month blocks, 20,000 paths, a
fixed seed). This module uses the engine's own monthly data instead of
downloading, and resamples stocks, T-bills and bonds *for the same months*, so
a rule that changes its stock share month by month can be run over each
made-up path. ``risk.py`` and the what-if tool are unchanged.

One made-up path is 36 months, six 6-month blocks drawn at random from history:
- months 1-12 feed the rules' signals (trend and volatility look back);
- months 13-24 let the rule run, so the floor rule enters the measured year
  with a realistic state;
- months 25-36 are the measured year (labelled January-December).

The chance is the share of the 20,000 measured years that lost more than the
limit. *Typical return* is the growth rate across all the made-up years
(geometric mean). Next to them, the same rule run once over the real history
gives the share of actual calendar years past the limit: the made-up years
come from that history, so a large gap between the two columns is a warning.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import numpy as np
import pandas as pd

from engine import rules
from engine.data import CASH, Data
from engine.loss import CALENDAR, ROLLING, check
from engine.view import View

BLOCK_MONTHS = 6          # risk.py: RISK_BLOCK_DAYS = 126 trading days
N_PATHS = 20_000          # risk.py: RISK_N_SIMS
SEED = 7                  # risk.py: RISK_SEED
PATH_MONTHS = 36
STOCK, BONDS = "us_equity", "us_bond_core"

# The settings shown for each rule (the dial the user turns).
DIALS = {
    rules.FIXED: [round(x, 2) for x in np.arange(0.05, 1.0001, 0.05)],
    rules.TREND: [round(x, 2) for x in np.arange(0.1, 1.0001, 0.1)],
    rules.VOL: [round(x, 3) for x in np.arange(0.01, 0.1501, 0.01)],
    rules.FLOOR: [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0],
}
LABELS = {rules.FIXED: "Stocks + T-bills", rules.TREND: "Trend filter (10 months)",
          rules.VOL: "Volatility target", rules.FLOOR: "Floor rule (CPPI)"}
UNITS = {rules.FIXED: "stock share", rules.TREND: "stock share when trend is up",
         rules.VOL: "target volatility", rules.FLOOR: "multiplier"}


@dataclass
class Option:
    family: str           # rule, or "mix" for a fixed stock/bond mix
    label: str
    setting: float
    chance: float         # share of made-up years losing more than the limit
    chance_2x: float      # ... more than twice the limit
    typical: float        # geometric-mean yearly return over the made-up years
    median: float
    bad_5th: float        # 1-in-20 worst made-up year
    actual_years: str     # "k of n" real calendar (or 12-month) windows past the limit
    actual_rate: float
    actual_return: float  # yearly return of the same rule run over the real history
    fitted_now: bool = False


def _paths(n_hist: int, rng: np.random.Generator) -> np.ndarray:
    nb = PATH_MONTHS // BLOCK_MONTHS
    starts = rng.integers(0, n_hist - BLOCK_MONTHS + 1, size=(N_PATHS, nb))
    return (starts[:, :, None] + np.arange(BLOCK_MONTHS)).reshape(N_PATHS, PATH_MONTHS)


def _year(R: np.ndarray) -> np.ndarray:
    """Return of the measured year (last 12 months) of each simulated path."""
    return np.prod(1.0 + R[:, -12:], axis=1) - 1.0


def _summarise(y: np.ndarray, limit: float) -> dict:
    return {"chance": float(np.mean(y < -limit)), "chance_2x": float(np.mean(y < -2 * limit)),
            "typical": float(np.exp(np.mean(np.log1p(y))) - 1.0), "median": float(np.median(y)),
            "bad_5th": float(np.percentile(y, 5))}


LEVELS = (0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10)


def pick(options: list[Option], levels=LEVELS) -> list[tuple[float, Option]]:
    """For each accepted chance level, the option with the highest typical return
    whose chance is at or below it. A level that picks the same option as the
    level before it is left out."""
    out = []
    for lv in levels:
        ok = [o for o in options if o.chance <= lv + 1e-12]
        if not ok:
            continue
        best = max(ok, key=lambda o: (o.typical, -o.chance))
        if out and out[-1][1] is best:
            continue
        out.append((lv, best))
    return out


def build(data: Data, limits=(0.05, 0.10, 0.15), definitions=(CALENDAR, ROLLING),
          as_of=None, start=None, cost_bps: float = 5.0) -> dict:
    as_of = pd.Timestamp(as_of or data.end)
    view = View(data, as_of)
    H = view.returns([STOCK, CASH, BONDS]).dropna()
    if start is not None:
        H = H.loc[pd.Timestamp(start):]
    if len(H) < PATH_MONTHS * 2:
        raise ValueError("too little common history for the menu")
    X = H.to_numpy()
    idx = _paths(len(H), np.random.default_rng(SEED))
    S, C, B = X[idx, 0], X[idx, 1], X[idx, 2]
    months = np.tile(np.arange(1, 13), PATH_MONTHS // 12)
    real_months = np.asarray(H.index.month)
    # The scoreboard's "at the limit" methods fit on all stock/T-bill history up to
    # the last December; do the same so *(fitted)* is the setting they hold now.
    last_dec = as_of if as_of.month == 12 else pd.Timestamp(year=as_of.year - 1, month=12, day=31)
    F = view.returns([STOCK, CASH], end=last_dec).dropna()

    def run_paths(rule, p, lim, d, safe=C):
        return _year(rules.simulate(rule, p, S, safe, months, limit=lim, definition=d,
                                    cost_bps=cost_bps))

    def run_real(rule, p, lim, d, safe):
        r = rules.simulate(rule, p, H[STOCK].to_numpy()[None, :], H[safe].to_numpy()[None, :],
                           real_months, limit=lim, definition=d, cost_bps=cost_bps)[0]
        s = pd.Series(r, index=H.index[rules.WARMUP:])
        c = check(s, lim, d)
        return c, float((1 + s).prod() ** (12 / len(s)) - 1)

    cache: dict[tuple, np.ndarray] = {}
    result = {"generated_at": dt.datetime.now().isoformat(timespec="seconds"),
              "snapshot": data.snapshot, "as_of": f"{as_of:%Y-%m}",
              "history": f"{H.index[0]:%Y-%m} to {H.index[-1]:%Y-%m}", "history_months": len(H),
              "paths": N_PATHS, "block_months": BLOCK_MONTHS, "seed": SEED, "cost_bps": cost_bps,
              "menus": {}}
    for d in definitions:
        for lim in limits:
            opts: list[Option] = []
            for rule, dial in DIALS.items():
                # the setting the walk-forward method would use now (fitted on all history)
                fitted, _ = rules.fit(rule, F[STOCK], F[CASH], limit=lim, definition=d,
                                      cost_bps=cost_bps)
                for p in sorted(set(dial) | {fitted}):
                    # rules other than the floor don't depend on the limit or definition
                    key = (rule, p) if rule != rules.FLOOR else (rule, p, lim, d)
                    if key not in cache:
                        cache[key] = run_paths(rule, p, lim, d)
                    c, ret = run_real(rule, p, lim, d, CASH)
                    opts.append(Option(rule, LABELS[rule], float(p),
                                       **_summarise(cache[key], lim),
                                       actual_years=c.summary(), actual_rate=c.breach_rate,
                                       actual_return=ret, fitted_now=bool(p == fitted)))
            for share in (0.6, 0.4):
                key = ("mix", share)
                if key not in cache:
                    cache[key] = run_paths(rules.FIXED, share, lim, d, safe=B)
                c, ret = run_real(rules.FIXED, share, lim, d, BONDS)
                opts.append(Option("mix", f"{share:.0%}/{1 - share:.0%} stocks/bonds", share,
                                   **_summarise(cache[key], lim), actual_years=c.summary(),
                                   actual_rate=c.breach_rate, actual_return=ret))
            picks = pick(opts)
            result["menus"][f"{round(lim * 100)}pct-{'cal' if d == CALENDAR else 'r12'}"] = {
                "limit": lim, "definition": d,
                "options": [o.__dict__ for o in opts],
                "menu": [{"accept": lv, **o.__dict__} for lv, o in picks],
            }
    return result


# ---------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------
def _pct(x, d=1) -> str:
    return "–" if x is None or pd.isna(x) else f"{100 * x:.{d}f}%"


def _setting(o: dict) -> str:
    if o["family"] == "mix":
        return "–"
    if o["family"] == rules.FLOOR:
        s = f"multiplier {o['setting']:g}"
    elif o["family"] == rules.VOL:
        s = f"target {o['setting']:.1%}"
    else:
        s = f"{o['setting']:.0%} stocks"
    return s + (" *(fitted)*" if o["fitted_now"] else "")


def _row(o: dict, slope: str = "") -> str:
    return (f"| {o['label']} | {_setting(o)} | {_pct(o['chance'])} | {_pct(o['chance_2x'])} "
            f"| {_pct(o['typical'])} | {_pct(o['bad_5th'])} | {o['actual_years']} "
            f"| {_pct(o['actual_return'])} |" + (f" {slope} |" if slope != "" else ""))


HEAD = ("| Rule | Setting | Chance of a year past the limit | Chance past twice the limit "
        "| Typical return/yr | 1-in-20 worst year | Actual years past the limit (in-sample) "
        "| Actual return/yr (in-sample) |")


def render(result: dict) -> str:
    lines = [
        "# The menu: chance of breaking the limit, and what it buys", "",
        f"Generated {result['generated_at']}, data snapshot `{result['snapshot']}`, as of "
        f"{result['as_of']}. No LLM calls.", "",
        f"Each option was run over {result['paths']:,} made-up 36-month paths, each built from "
        f"six {result['block_months']}-month stretches of real history ({result['history']}) "
        f"picked at random. Stocks, T-bills and bonds always come from the same months. The last 12 "
        f"months of each path are the measured year. Trading costs {result['cost_bps']:g} bp per "
        "unit traded.", "",
        "- **Chance of a year past the limit**: share of the made-up years that lost more than "
        "the limit.",
        "- **Typical return**: growth rate across all the made-up years.",
        "- **Actual years past the limit**: the same rule run once over the real history, "
        "with each year's (or 12-month window's) loss counted. This is in-sample: the rules "
        "below are not fitted to it, but the made-up years are drawn from it. When the chance "
        "is well below the actual rate, the made-up years are missing the long slides (2000–02, "
        "2008) that 6-month stretches break up.",
        "- *(fitted)* marks the setting the scoreboard's \"at the limit\" method holds now "
        "(largest setting whose worst loss on all stock/T-bill history up to last December "
        "stayed within the limit).",
        "- Monthly data: a fall inside a month is not seen until month-end, so the floor rule's "
        "chances are for monthly checks.", "",
    ]
    for key, m in result["menus"].items():
        lim, d = m["limit"], m["definition"]
        how = "calendar year" if d == CALENDAR else "any 12 months"
        lines += [f"## Lose at most {lim:.0%} ({how})", "",
                  "For each chance you accept of a year past the limit, the option with the "
                  "highest typical return whose chance is at or below it. *Extra return per point* "
                  "compares each row with the row above.", "",
                  "| Accepted chance | " + HEAD[2:] + " Extra return per point |",
                  "|--:|---|---|--:|--:|--:|--:|--:|--:|--:|"]
        prev = None
        for o in m["menu"]:
            slope = "–"
            if prev is not None and o["chance"] > prev["chance"] + 1e-12:
                slope = _pct((o["typical"] - prev["typical"]) / (100 * (o["chance"] - prev["chance"])), 2)
            lines.append(f"| up to {_pct(o['accept'], 1)} " + _row(o, slope))
            prev = o
        lines += ["", "<details>", f"<summary>All options, {lim:.0%} ({how})</summary>", "",
                  HEAD, "|---|---|--:|--:|--:|--:|--:|--:|"]
        for o in sorted(m["options"], key=lambda o: (o["family"], o["setting"])):
            lines.append(_row(o))
        lines += ["", "</details>", ""]
    return "\n".join(lines)


__all__ = ["build", "render", "pick", "LEVELS", "Option", "DIALS", "N_PATHS", "BLOCK_MONTHS", "SEED"]
