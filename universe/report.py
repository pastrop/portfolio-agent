"""Markdown report for one universe build (``build.build_universe`` output)."""

from __future__ import annotations

import pandas as pd


def _pct(x, digits=1) -> str:
    return "–" if x is None or pd.isna(x) else f"{100 * x:.{digits}f}%"


def _money(x) -> str:
    if x is None or pd.isna(x):
        return "–"
    for unit, div in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(x) >= div:
            return f"${x / div:.1f}{unit}"
    return f"${x:.0f}"


def _copies(e: dict, n: int = 4) -> str:
    others = [m for m in e["members"] if m != e["representative"]]
    if not others:
        return "–"
    more = f" +{len(others) - n}" if len(others) > n else ""
    return ", ".join(others[:n]) + more


def _exposure_table(rows: list[dict]) -> list[str]:
    out = ["| Asset class | Fund | Name | Cost | $/day | Vol | R² by earlier | History from | Near-copies |",
           "|---|---|---|--:|--:|--:|--:|---|---|"]
    for e in rows:
        out.append(
            f"| {e['asset_class']} | **{e['representative']}** | {str(e['name'])[:44]} "
            f"| {_pct((e['expense_ratio_pct'] or 0) / 100, 2)} | {_money(e['dollar_volume'])} "
            f"| {_pct(e['vol'])} | {e['span_r2']:.2f} | {e['history_start'][:4]} | {_copies(e)} |")
    return out


def _explained(e: dict) -> str:
    parts = [f"{w:.2f}×{s}" for s, w in e["explained_by"][:4]]
    return " + ".join(parts) if parts else "–"


def render(result: dict, multi_asset: list[dict] | None = None,
           unclassified_top: int = 15) -> str:
    d, f = result["data"], result["funnel"]
    cfg = result["config"]
    ex = result["exposures"]
    lines = [
        f"# Fund universe as of {result['as_of']}",
        "",
        f"Source: {d['source']}. Catalogue {d['catalogue_date']}, prices through "
        f"{d['prices_through']}, statistics window {d['window'][0]} → {d['window'][1]} "
        f"(weekly returns). Size and cost filters "
        f"{'applied (today’s values)' if d['current_values_applied'] else 'NOT applied (no point-in-time values)'}.",
        "",
        "## Funnel",
        "",
        "| Step | Funds |", "|---|--:|",
    ]
    lines += [f"| {k.replace('_', ' ')} | {v:,} |" for k, v in f.items()]
    lines += ["", "Why funds were left out (first rule each one failed):", "",
              "| Reason | Funds |", "|---|--:|"]
    lines += [f"| {k} | {v:,} |" for k, v in result["reasons"].items() if k != "eligible"]

    rules = cfg["rules"]
    lines += [
        "", "## Rules used", "",
        f"- Eligible: ≥{rules['min_history_years']:g} years of prices, median "
        f"{_money(rules['min_dollar_volume'])}/day traded over the last "
        f"{rules['liquidity_days']} days, net assets ≥ {_money(rules['min_net_assets'])}, "
        f"cost ≤ {rules['max_expense_ratio_pct']}%, not leveraged/inverse/ETN, category allowed.",
        f"- Near-copies: every pair in a cluster has weekly correlation ≥ {cfg['copy_min_corr']} "
        f"and volatilities within {cfg['copy_max_vol_ratio']}×. Representative: lowest cost among "
        f"members trading ≥ {_money(cfg['rep_min_dollar_volume'])}/day.",
        f"- Candidates: **core** = one per core asset class, broadest first; **extended** = one "
        f"flagship per other category (the most typical cluster among those trading ≥ "
        f"{cfg['flagship_min_traded_share']:.0%} of the category leader); **granular** = every other cluster.",
        f"- Distinct: the funds already kept (long-only, no borrowing, the "
        f"{cfg['span_max_regressors']} most correlated) reproduce at most {cfg['span_max_r2']:.0%} "
        f"({cfg['span_max_r2_granular']:.0%} for granular) of its weekly variance, measured out of "
        f"sample (fit on alternate weeks, scored on the others), and ≥ "
        f"{_pct(cfg['span_min_resid_vol'])}/yr of volatility is left over.",
        "",
    ]
    for level, title in (("core", "Core list"), ("extended", "Extended additions"),
                         ("granular", "Granular additions")):
        rows = [e for e in ex if e["list_level"] == level]
        if not rows:
            continue
        lines += [f"## {title} ({len(rows)})", ""]
        if level == "granular" and len(rows) > 30:
            lines += [", ".join(f"{e['representative']} ({e['asset_class'].replace('_equity', '')})"
                                for e in rows), ""]
        else:
            lines += _exposure_table(rows) + [""]

    dropped_core = [s for s in result["spanned"] if s["list_level"] == "core"]
    if dropped_core:
        lines += ["## Core candidates that other core funds reproduce", "",
                  "| Asset class | Fund | R² | Left over | Reproduced by |", "|---|---|--:|--:|---|"]
        lines += [f"| {s['asset_class']} | {s['representative']} | {s['span_r2']:.2f} | "
                  f"{_pct(s['span_resid_vol'])} | {_explained(s)} |" for s in dropped_core]
        lines.append("")
    if multi_asset:
        lines += ["## Evidence: allocation funds are mixes of the core list", "",
                  "| Fund | Name | R² on core list | Left over | Weights |", "|---|---|--:|--:|---|"]
        lines += [f"| {m['symbol']} | {str(m['name'])[:40]} | {m['r2']:.3f} | {_pct(m['resid_vol'])} | "
                  + ", ".join(f"{w:.2f} {s}" for s, w in m["weights"][:5]) + " |" for m in multi_asset]
        lines.append("")

    scr = result.get("screen")
    if isinstance(scr, pd.DataFrame):
        unc = scr[scr["reason"].astype(str).str.startswith("unclassified")]
        unc = unc.sort_values("net_assets", ascending=False).head(unclassified_top)
        if len(unc):
            lines += ["## Largest unclassified funds (need a category decision)", "",
                      "| Fund | Name | Net assets | Note |", "|---|---|--:|---|"]
            lines += [f"| {s} | {str(r['name'])[:45]} | {_money(r['net_assets'])} | {r['asset_class']} |"
                      for s, r in unc.iterrows()]
            lines.append("")
    return "\n".join(lines)
