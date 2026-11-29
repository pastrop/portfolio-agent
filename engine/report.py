"""Markdown scoreboard from ``scoreboard.run`` output."""

from __future__ import annotations

import pandas as pd

from engine.data import STANDINS, Data, spikes, splice_evidence
from engine.loss import CALENDAR, ROLLING
from engine.scoreboard import MATCHED, wilson

ORDER = {"baseline": 0, "candidate": 1, "reference": 2}


def _pct(x, d=1, sign=False) -> str:
    if x is None or pd.isna(x):
        return "–"
    return f"{100 * x:+.{d}f}%" if sign else f"{100 * x:.{d}f}%"


def _breaches(lc: dict) -> str:
    return f"{lc['breaches']} of {lc['windows']}"


def _verdict(r: dict) -> str:
    v = r["verdict"]
    return "**eligible**" if v == "eligible" else v.replace("not eligible: ", "no: ")


def _board_table(rows: list[dict]) -> list[str]:
    head =("| Method | Return/yr | Volatility | Worst calendar year | Worst 12 months | Max drawdown "
            "| Years past limit | 12-month windows past limit | Turnover/yr | Verdict |")
    out = [head, "|---|--:|--:|--:|--:|--:|--:|--:|--:|---|"]
    for r in sorted(rows, key=lambda x: (ORDER[x["family"]], -x["cagr"])):
        cal, roll = r["loss"][CALENDAR], r["loss"][ROLLING]
        name = r["method"] + (" *(matched)*" if r["method"] == MATCHED else "")
        out.append(
            f"| {name} | {_pct(r['cagr'])} | {_pct(r['vol'])} | {_pct(cal['worst'])} ({cal['worst_at']}) "
            f"| {_pct(roll['worst'])} | {_pct(r['max_dd'])} | {_breaches(cal)} | {_breaches(roll)} "
            f"| {r['turnover_per_year']:.2f} | {_verdict(r)} |")
    return out


def _tool_outputs(result: dict) -> list[str]:
    board = result["boards"].get("recent")
    if not board:
        return []
    out = ["## The old tool's saved outputs against the baselines", "",
           f"Recent board, {board['start']} to {result['end']}, calendar-year limit. The saved "
           "outputs were chosen in 2026 by an LLM that knew how 2008–2025 went, so their "
           "record here is hindsight. The baselines' records are out of sample. "
           "*Since made* is each output's real, live record so far.", ""]
    for key, blob in board["specs"].items():
        if not key.endswith("cal"):
            continue
        refs = [r for r in blob["rows"] if r["family"] == "reference"]
        if not refs:
            continue
        cap = blob["spec"]["loss_limit"]
        out += [f"### Built for a {cap:.0%} cap", "",
                "| Portfolio | Claimed return | Claimed max drawdown | Return/yr | Worst calendar year "
                "| Worst 12 months | Max drawdown | Years past cap | 12-month windows past cap | Since made |",
                "|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|"]
        base_names = (MATCHED, "60/40 stocks/bonds", "40/60 stocks/bonds", "Risk parity, core list")
        bases = [r for r in blob["rows"] if r["method"] in base_names]
        for r in refs + sorted(bases, key=lambda x: base_names.index(x["method"])):
            ref = r.get("reference", {})
            cal, roll = r["loss"][CALENDAR], r["loss"][ROLLING]
            live = (f"{_pct(ref['live_return'], sign=True)} ({ref['live_months']} mo)"
                    if ref.get("live_months") else "–")
            name = r["method"].replace("Saved output ", "") if ref else f"*{r['method']}*"
            out.append(
                f"| {name} | {_pct(ref.get('claimed_return'))} | {_pct(ref.get('claimed_max_dd'))} "
                f"| {_pct(r['cagr'])} | {_pct(cal['worst'])} ({cal['worst_at']}) | {_pct(roll['worst'])} "
                f"| {_pct(r['max_dd'])} | {_breaches(cal)} | {_breaches(roll)} | {live} |")
        out.append("")
    return out


def _promises(result: dict) -> list[str]:
    rows = []
    for bname, board in result["boards"].items():
        for key, blob in board["specs"].items():
            for r in blob["rows"]:
                if r["promised_cagr"] is not None:
                    lc = r["loss"][blob["spec"]["loss_definition"]]
                    rows.append((blob["label"], r["method"], r["promised_cagr"], r["cagr"],
                                 lc["worst"], blob["spec"]["loss_limit"], _breaches(lc)))
    if not rows:
        return []
    out = ["## What the optimizer promised and what it delivered", "",
           "At each decision the optimizer reports the return its weights earned over its own "
           "estimation window: its promise. Delivered is the out-of-sample return.", "",
           "| Spec | Method | Promised/yr | Delivered/yr | Worst window | Breaches |",
           "|---|---|--:|--:|--:|--:|"]
    out += [f"| {s} | {m} | {_pct(p)} | {_pct(c)} | {_pct(w)} vs limit {_pct(-lim, 0)} | {b} |"
            for s, m, p, c, w, lim, b in rows]
    return out + [""]


def _headline(result: dict) -> list[str]:
    out = ["## Headline", ""]
    for bname, board in result["boards"].items():
        for key, blob in board["specs"].items():
            if not key.endswith("cal"):
                continue
            rows = blob["rows"]
            base = next((r for r in rows if r["method"] == MATCHED), None)
            elig = [r for r in rows if r["verdict"] == "eligible"]
            if base is None:
                continue
            lc = base["loss"][CALENDAR]
            lo, hi = wilson(lc["breaches"], lc["windows"])
            line = (f"- **{bname.capitalize()} board, {blob['label']}.** Matched baseline: "
                    f"{_pct(base['cagr'])}/yr, {lc['breaches']} of {lc['windows']} years past the limit "
                    f"(90% interval for the yearly breach chance: {_pct(lo, 0)}–{_pct(hi, 0)}). ")
            if elig:
                best = max(elig, key=lambda r: r["cagr"])
                bl = best["loss"][CALENDAR]
                line += (f"Eligible: {', '.join(r['method'] for r in elig)}. Best: {best['method']}, "
                         f"{_pct(best['cagr'])}/yr, {bl['breaches']} of {bl['windows']} years past the "
                         f"limit, worst year {_pct(bl['worst'])} ({bl['worst_at']}).")
            else:
                cands = [r for r in rows if r["family"] != "reference" and r is not base]
                top = max(cands, key=lambda r: r["cagr"]) if cands else None
                line += "No method is eligible."
                if top:
                    tl = top["loss"][CALENDAR]
                    line += (f" Highest return: {top['method']}, {_pct(top['cagr'])}/yr with "
                             f"{tl['breaches']} of {tl['windows']} years past the limit.")
            out.append(line)
    return out + [""]


def _data_section(result: dict, data: Data | None) -> list[str]:
    if data is None:
        return []
    out = ["## Data", "",
           f"Snapshot `{result['snapshot']}`: ETF prices through {data.info.get('etf_prices_through')}, "
           f"stand-ins through {data.info.get('standins_through')} (fetched "
           f"{data.info.get('standins_fetched_at')}), months through {result['end']}. Source: Yahoo Finance.", "",
           "Each core asset class is the pipeline's ETF near-copy chain, extended back with a stand-in fund. "
           "How closely the two moved while both existed (monthly returns):", "",
           "| Exposure | Switch | From → to (older) | Overlap | Correlation | Tracking error | Return gap/yr |",
           "|---|---|---|--:|--:|--:|--:|"]
    for key in STANDINS:
        for e in splice_evidence(data, key):
            out.append(
                f"| {key} | {e['switch']} | {e['newer']} → {e['older']} (from {e['older_from']}) "
                f"| {e['overlap_months']} mo | {e.get('corr', float('nan')):.3f} "
                f"| {_pct(e.get('tracking_error'))} | {_pct(e.get('return_gap'), 2, sign=True)} |")
    out.append("")
    return out


def _variants(counts: pd.DataFrame | None) -> list[str]:
    if counts is None or counts.empty:
        return []
    grid = counts.pivot(index="family", columns="spec", values="configs").fillna(0).astype(int)
    grid = grid.reindex([f for f in ORDER if f in grid.index])
    grid = grid[sorted(grid.columns, key=lambda c: (int(c.split("%")[0]), c.endswith("12m")))]
    out = ["## Variants tried", "",
           "Distinct method configurations ever scored per spec, from the trial log "
           "(`engine/output/trials.jsonl`). A best-of-many result should be discounted by this count.", "",
           "| Family | " + " | ".join(grid.columns) + " |", "|---|" + "--:|" * len(grid.columns)]
    out += [f"| {fam} | " + " | ".join(str(v) for v in row) + " |" for fam, row in grid.iterrows()]
    return out + [""]


def render(result: dict, data: Data | None = None, counts: pd.DataFrame | None = None,
           spike_rows: list[dict] | None = None) -> str:
    lines = [
        "# Scoreboard", "",
        f"Generated {result['generated_at']} from code `{result['code']}`, data snapshot "
        f"`{result['snapshot']}`. No LLM calls.", "",
        "Every row is an out-of-sample record. At each decision date a method saw only data up to "
        "that date, chose weights, and held them to the next decision. Portfolios are rebalanced "
        "monthly, and trading costs 5 bps per unit traded. *Years past limit* counts calendar years "
        "that lost more than the limit; *12-month windows* checks every 12-month span. "
        "A candidate is **eligible** if its breach rate is within the tolerance (1 year in 20) "
        "**and** it beat the matched baseline (stocks + T-bills, with the stock share set each "
        "December so the worst loss so far stays within the limit) with no more breaches.", "",
    ]
    lines += _headline(result)
    lines += _tool_outputs(result)
    for bname, board in result["boards"].items():
        lines += [f"## {bname.capitalize()} board: {board['start']} to {result['end']}", ""]
        for key, blob in board["specs"].items():
            rolling = blob["spec"]["loss_definition"] == ROLLING
            title = f"### {blob['label'][0].upper()}{blob['label'][1:]}"
            if rolling:
                lines += ["<details>", f"<summary>{blob['label'].capitalize()}</summary>", ""]
            else:
                lines += [title, ""]
            lines += _board_table(blob["rows"])
            if blob["skipped"]:
                why = sorted({s["why"].split(": ", 1)[-1] for s in blob["skipped"]})
                lines += ["", f"Not enough history on this board for: "
                              f"{', '.join(s['method'] for s in blob['skipped'])} ({'; '.join(why)})."]
            lines += ["", "</details>", ""] if rolling else [""]
    lines += _promises(result)
    lines += _data_section(result, data)
    if spike_rows:
        lines += ["One-day moves in stand-in data that reversed the next day (likely bad prints; "
                  "they cancel within the month, so monthly returns are barely affected): "
                  + "; ".join(f"{s['ticker']} {s['date']} {_pct(s['move'], 1, True)} then "
                              f"{_pct(s['next_day'], 1, True)}" for s in spike_rows) + ".", ""]
    lines += _variants(counts)
    return "\n".join(lines)


__all__ = ["render", "spikes"]
