"""
Command line:

    python -m universe fetch               # download / refresh the cache
    python -m universe build [--as-of D]   # one list -> universe/output/
    python -m universe history             # point-in-time lists, year-ends

No API key needed; everything comes from Yahoo Finance and is cached under
``universe/.cache`` (gitignored).
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import pandas as pd

from universe import build, categories, report, sources
from universe.rules import OTC_EXCHANGES, first_valid_dates

OUT = Path(__file__).resolve().parent / "output"


def _need_metadata(adj: pd.DataFrame, dv: pd.DataFrame, years: range,
                   min_dollar_volume: float = 2e6) -> list[str]:
    """Funds that pass a loose history + liquidity check at any year-end in
    ``years`` or at the last price date: the only ones whose category we need."""
    first = first_valid_dates(adj)
    dates = [pd.Timestamp(f"{y}-12-31") for y in years] + [adj.index.max()]
    need: set[str] = set()
    for d in dates:
        ok = (first <= d - pd.DateOffset(years=3)) & (
            dv.loc[:d].tail(126).median() >= min_dollar_volume)
        need |= set(adj.columns[ok.fillna(False)])
    return sorted(need)


def cmd_fetch(a: argparse.Namespace) -> None:
    cat = sources.fetch_catalogue(a.cache, refresh=a.refresh)
    pre = cat[(cat["quote_type"] == "ETF") & ~cat["symbol"].astype(str).str.startswith("^")
              & ~cat["exchange"].isin(OTC_EXCHANGES)
              & (cat["net_assets"].fillna(0) >= a.min_assets)]
    print(f"catalogue {len(cat):,} rows; downloading prices for {len(pre):,} funds "
          f"with net assets >= ${a.min_assets / 1e6:.0f}M")
    adj, dv = sources.fetch_prices(pre["symbol"], a.cache, refresh=a.refresh)
    need = _need_metadata(adj, dv, range(2007, pd.Timestamp.today().year))
    cats = sources.fetch_categories(categories.query_names(), a.cache, refresh=a.refresh)
    missing = [s for s in need if s not in set(cats["symbol"])]
    print(f"{len(cats):,} funds categorised in bulk; {len(missing):,} of the {len(need):,} "
          f"that could ever be eligible need a per-fund lookup")
    md = sources.fetch_metadata(missing, a.cache, refresh=a.refresh)
    if "error" in md:
        print(f"per-fund lookups failed for {int(md['error'].notna().sum())} (rerun to retry)")


def _build_one(inputs: build.Inputs, as_of, out: Path, write: bool = True) -> dict:
    res = build.build_universe(as_of, inputs=inputs)
    if write:
        out.mkdir(parents=True, exist_ok=True)
        multi = build.multi_asset_check(res, inputs)
        build.save(res, out)
        (out / f"universe_{res['as_of']}.md").write_text(report.render(res, multi))
    return res


def cmd_build(a: argparse.Namespace) -> None:
    inputs = build.load_inputs(a.cache)
    res = _build_one(inputs, a.as_of or inputs.adj.index.max(), a.out)
    f = res["funnel"]
    print(json.dumps(f, indent=1))
    print("core:", ", ".join(f"{e['representative']} ({e['asset_class']})"
                             for e in res["exposures"] if e["list_level"] == "core"))
    print(f"wrote {a.out}/universe_{res['as_of']}.json and .md")


def cmd_history(a: argparse.Namespace) -> None:
    inputs = build.load_inputs(a.cache)
    dates = [pd.Timestamp(f"{y}-12-31") for y in range(a.start, a.end + 1)]
    dates.append(inputs.adj.index.max())
    rows = []
    for d in dates:
        res = _build_one(inputs, d, a.out / "history", write=a.write_each)
        ex = res["exposures"]
        rows.append({
            "as_of": res["as_of"],
            "cash": res["cash"],
            "eligible": res["funnel"]["eligible"],
            "clusters": res["funnel"]["near_copy_clusters"],
            "core": [e["representative"] for e in ex if e["list_level"] == "core"],
            "core_classes": [e["asset_class"] for e in ex if e["list_level"] == "core"],
            "extended": sum(e["list_level"] == "extended" for e in ex),
            "granular": sum(e["list_level"] == "granular" for e in ex),
            "lists": {lvl: [e["representative"] for e in ex if e["list_level"] == lvl]
                      for lvl in ("core", "extended", "granular")},
            "chains": {e["representative"]: e["history_chain"] for e in ex},
        })
        print(rows[-1]["as_of"], len(rows[-1]["core"]), rows[-1]["extended"],
              rows[-1]["granular"], " ".join(rows[-1]["core"]), flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "history.json").write_text(json.dumps(rows, indent=1))
    md = ["# Point-in-time core lists", "",
          "Each row is built only from prices up to that date (size and cost filters "
          "apply only to the latest row).", "",
          "| As of | Eligible | Clusters | Core | Extended | Granular | Core funds |",
          "|---|--:|--:|--:|--:|--:|---|"]
    md += [f"| {r['as_of']} | {r['eligible']} | {r['clusters']} | {len(r['core'])} | "
           f"{r['extended']} | {r['granular']} | {' '.join(r['core'])} |" for r in rows]
    (a.out / "history.md").write_text("\n".join(md) + "\n")
    print(f"wrote {a.out}/history.json and history.md")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m universe", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cache", type=Path, default=sources.DEFAULT_CACHE)
    p.add_argument("--out", type=Path, default=OUT)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="download catalogue, prices, categories")
    f.add_argument("--refresh", action="store_true", help="ignore the cache")
    f.add_argument("--min-assets", type=float, default=5e7)
    b = sub.add_parser("build", help="build one list")
    b.add_argument("--as-of", default=None)
    h = sub.add_parser("history", help="point-in-time lists at year-ends")
    h.add_argument("--start", type=int, default=2007)
    h.add_argument("--end", type=int, default=2025)
    h.add_argument("--write-each", action="store_true", help="also write each year's report")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, stream=sys.stderr)
    {"fetch": cmd_fetch, "build": cmd_build, "history": cmd_history}[a.cmd](a)


if __name__ == "__main__":
    main()
