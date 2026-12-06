"""
Build the candidate list of distinct exposures for one as-of date.

    inputs = load_inputs()                      # cached catalogue/metadata/prices
    result = build_universe("2026-11-27", inputs=inputs)
    result["exposures"]                         # kept exposures, core first

Steps (all deterministic):
  1. rules.screen        eligibility at ``as_of``
  2. near-copy clusters  on weekly returns over the trailing window
  3. representative      cheapest member among the liquid ones
  4. distinct exposures  cash; core = the most-traded cluster of each core
                         asset class, broadest first (CORE_ORDER); extended
                         = the most-traded cluster of each other category;
                         granular = every other cluster.  Keep a cluster
                         only if the kept set can't reproduce it
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from universe import rules as rules_mod
from universe import sources, stats
from universe.categories import CORE, CORE_ORDER, CRYPTO, EXTENDED, GRANULAR, MUNI


@dataclass(frozen=True)
class Config:
    rules: rules_mod.Rules = field(default_factory=rules_mod.Rules)
    tiers: tuple[str, ...] = (CORE, EXTENDED, GRANULAR)
    window_years: float = 3.0
    copy_min_corr: float = 0.97          # near-copy: weekly correlation ...
    copy_max_vol_ratio: float = 1.25     # ... and volatility within 25%
    span_max_r2: float = 0.90            # distinct: kept funds reproduce <= 90% of its variance
    span_max_r2_granular: float = 0.80   # ... stricter for the granular remainder
    span_min_resid_vol: float = 0.015    # ... and >= 1.5%/yr is left over (screens out cash-likes)
    span_max_total_weight: float | None = 1.0  # replicate without borrowing
    span_max_regressors: int | None = 12  # ... from its 12 most-correlated kept funds
    rep_min_dollar_volume: float = 25e6  # representative: prefer >= $25M/day
    flagship_min_traded_share: float = 0.10  # flagship: trades >= 10% of the group leader
    cash_max_vol: float = 0.003          # cash: weekly vol <= 0.3%/yr (T-bill funds)
    current_values_max_age_days: int = 400  # AUM/cost filters only near the catalogue date


@dataclass
class Inputs:
    funds: pd.DataFrame          # index symbol: name, exchange, net_assets, expense_ratio_pct, category, legal_type
    adj: pd.DataFrame            # adjusted close, dates x symbols
    dv: pd.DataFrame             # dollar volume, dates x symbols
    first: pd.Series             # first price date per symbol
    catalogue_date: pd.Timestamp
    n_catalogue: int             # ETFs on the screener
    n_downloaded: int            # ETFs with price history (download prefilter)


def load_metadata_cache(cache_dir: Path) -> pd.DataFrame:
    """Category per fund: bulk screener membership first, per-fund
    ``Ticker.info`` (the fallback) where the screener had none."""
    cache_dir = Path(cache_dir)
    rows = [json.loads(p.read_text()) for p in sorted((cache_dir / "info").glob("*.json"))]
    info = (pd.DataFrame(rows).set_index("symbol") if rows
            else pd.DataFrame(columns=["category", "legalType"]))
    cat_path = cache_dir / "categories.csv"
    bulk = (pd.read_csv(cat_path).set_index("symbol")["category"] if cat_path.exists()
            else pd.Series(dtype=object))
    idx = info.index.union(bulk.index)
    out = pd.DataFrame(index=idx)
    out["category"] = bulk.reindex(idx).fillna(info["category"].reindex(idx))
    out["legalType"] = info["legalType"].reindex(idx) if "legalType" in info else None
    return out


def load_inputs(cache_dir: Path = sources.DEFAULT_CACHE) -> Inputs:
    cat = sources.fetch_catalogue(cache_dir)          # cached; never refetches here
    cat = cat[(cat["quote_type"] == "ETF") & ~cat["symbol"].astype(str).str.startswith("^")]
    funds = cat.set_index("symbol")[["name", "exchange", "net_assets", "expense_ratio_pct"]].copy()
    md = load_metadata_cache(cache_dir)
    funds["category"] = md["category"].reindex(funds.index)
    funds["legal_type"] = md["legalType"].reindex(funds.index)
    adj, dv = sources.load_prices(cache_dir)
    first = rules_mod.first_valid_dates(adj)
    return Inputs(funds=funds, adj=adj, dv=dv, first=first,
                  catalogue_date=pd.Timestamp(cat["fetched_at"].iloc[0]),
                  n_catalogue=len(funds), n_downloaded=int(adj.columns.isin(funds.index).sum()))


def _choose_rep(members: list[str], scr: pd.DataFrame, min_dv: float) -> str:
    df = scr.loc[members]
    liquid = df[df["dollar_volume"] >= min_dv]
    pool = liquid if len(liquid) else df
    ranked = pool.assign(er=pool["expense_ratio_pct"].fillna(9.99).round(3))
    return str(ranked.sort_values(["er", "dollar_volume"], ascending=[True, False]).index[0])


def _f(x) -> float | None:
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else float(x)


def build_universe(as_of, cfg: Config = Config(), inputs: Inputs | None = None) -> dict:
    inputs = inputs or load_inputs()
    adj = inputs.adj
    as_of = adj.index[adj.index <= pd.Timestamp(as_of)][-1]
    apply_current = (inputs.catalogue_date - as_of).days <= cfg.current_values_max_age_days

    # 1. eligibility -------------------------------------------------------
    funds = inputs.funds[inputs.funds.index.isin(adj.columns)]
    scr = rules_mod.screen(funds, adj, inputs.dv, as_of, cfg.rules, cfg.tiers,
                           apply_current, inputs.first)
    eligible = scr.index[scr["reason"].isna()].tolist()
    start = as_of - pd.DateOffset(years=cfg.window_years)
    r_df = stats.weekly_returns(adj[eligible], start, as_of)
    scr.loc[sorted(set(eligible) - set(r_df.columns)), "reason"] = "gaps in price history"
    syms = list(r_df.columns)
    r = r_df.to_numpy()
    vol = pd.Series(stats.annual_vol(r), index=syms)

    # 2-3. near-copy clusters and representatives ----------------------------
    d = stats.copy_distance(r, cfg.copy_min_corr, cfg.copy_max_vol_ratio)
    clusters = []
    for members_idx in stats.near_copy_clusters(d):
        members = [syms[i] for i in members_idx]
        aum = scr.loc[members, "net_assets"].fillna(0.0)
        traded = scr.loc[members, "dollar_volume"].fillna(0.0)
        dominant = str(traded.idxmax())
        rep = _choose_rep(members, scr, cfg.rep_min_dollar_volume)
        by_age = sorted(members, key=lambda s: (scr.at[s, "first_date"], s))
        sub = r[:, members_idx]
        clusters.append({
            "representative": rep,
            "tier": scr.at[dominant, "tier"],
            "asset_class": scr.at[dominant, "asset_class"],
            "category": scr.at[dominant, "category"],
            "members": sorted(members, key=lambda s: -traded[s]),
            # oldest first: a younger fund may have tracked something else before it
            # became a copy (SPYM, formerly SPLG, followed another index until 2017)
            "history_chain": by_age,
            "history_start": str(scr.at[by_age[0], "first_date"].date()),
            "net_assets": float(aum.sum()),
            "dollar_volume_total": float(scr.loc[members, "dollar_volume"].fillna(0.0).sum()),
            "min_pair_corr": float(np.corrcoef(sub, rowvar=False).min()) if len(members) > 1 else 1.0,
        })

    # 4. distinct exposures, stage by stage (lists are nested) ---------------
    # Cash: the cheapest liquid fund in the lowest-volatility band of the cash
    # category (T-bill funds; they don't cluster, their weekly returns being
    # mostly noise around the same rate).  The band adapts to the rate regime:
    # T-bill funds were more volatile in 2022 than in 2015.  None before
    # T-bill ETFs had 3 years of history: methods then use the T-bill rate.
    cash_class = [c for c in clusters if c["asset_class"] == "cash"]
    cash = None
    if cash_class:
        band = max(cfg.cash_max_vol, 1.5 * min(vol[c["representative"]] for c in cash_class))
        tbill_like = [c for c in cash_class if vol[c["representative"]] <= band]
        liquid = [c for c in tbill_like
                  if scr.at[c["representative"], "dollar_volume"] >= cfg.rep_min_dollar_volume]
        cash = min(liquid or tbill_like, key=lambda c: (
            round(_f(scr.at[c["representative"], "expense_ratio_pct"]) or 9.99, 3),
            vol[c["representative"]], c["representative"]))
    # Importance = dollar volume traded, summed over the cluster: ETF-specific
    # and point-in-time (Yahoo's net assets are fund-level, e.g. Vanguard ETFs
    # include their mutual-fund share classes, and only today's value exists).
    by_size = sorted((c for c in clusters if c is not cash),
                     key=lambda c: (-c["dollar_volume_total"], c["representative"]))
    # Who is a candidate at which level:
    #   core      the most-traded cluster of each core asset class
    #   extended  the most-traded cluster of each other core/extended category
    #             (Morningstar's own grouping of funds that do the same job)
    #   granular  every other cluster in an allowed tier
    # "Statistically distinct" alone favours idiosyncratic niche funds (a
    # thematic fund is very distinct) over broad tilts, so the first two
    # levels take one flagship per category and only the last takes the rest.
    # The flagship of a group (asset class or category) is its most TYPICAL
    # cluster among those the market actually uses: of the clusters trading
    # >= ``flagship_min_traded_share`` of the group leader's volume, the one
    # whose representative tracks the group's average most closely.  The
    # average is of volatility-scaled returns, one vote per fund, so a volatile
    # member can't drag it towards itself.  "Most traded" alone picked trading
    # favourites (ARKK for mid-cap growth, the 30-stock Dow for large value);
    # an unscaled average let a 2x-volatile options fund (IVOL) "typify" TIPS.
    z = r_df / r_df.std()

    def centrality(key: str) -> dict[int, float]:
        groups: dict[str, list[str]] = {}
        for s_ in syms:
            groups.setdefault(str(scr.at[s_, key]), []).append(s_)
        mean = {g: z[m].mean(axis=1).to_numpy() for g, m in groups.items()}
        return {id(c): float(np.corrcoef(r_df[c["representative"]].to_numpy(),
                                         mean[str(c[key])])[0, 1]) for c in clusters}

    def flagships(pool: list[dict], key: str) -> dict[str, dict]:
        cent = centrality(key)
        lead: dict[str, float] = {}
        for c in pool:
            g = str(c[key])
            lead[g] = max(lead.get(g, 0.0), c["dollar_volume_total"])
        best: dict[str, dict] = {}
        for c in pool:                          # pool is most-traded first
            g = str(c[key])
            if c["dollar_volume_total"] < cfg.flagship_min_traded_share * lead[g]:
                continue
            if g not in best or cent[id(c)] > cent[id(best[g])] + 1e-9:
                best[g] = c
        return best

    stage_of: dict[int, str] = {}
    core_pick = flagships([c for c in by_size if c["tier"] == CORE and c["asset_class"] != "cash"],
                          "asset_class")
    stage_of.update({id(c): "core" for c in core_pick.values()})
    core_categories = {c["category"] for c in core_pick.values()}
    ext_pick = flagships([c for c in by_size if id(c) not in stage_of
                          and c["tier"] in (CORE, EXTENDED) and c["category"] not in core_categories],
                         "category")
    stage_of.update({id(c): EXTENDED for c in ext_pick.values()})
    for c in by_size:
        if id(c) in stage_of:
            continue
        if c["tier"] in (CORE, EXTENDED, GRANULAR):
            stage_of[id(c)] = GRANULAR
        elif c["tier"] in cfg.tiers:                    # opt-in tiers: muni, crypto
            stage_of[id(c)] = c["tier"]
    levels = ["core", EXTENDED, GRANULAR, MUNI, CRYPTO]
    core_rank = {ac: i for i, ac in enumerate(CORE_ORDER)}
    core_seq = sorted(core_pick.values(), key=lambda c: core_rank.get(c["asset_class"], 99))
    head = [cash] if cash is not None else []
    if cash is not None:
        stage_of[id(cash)] = "core"
    ordered = head + core_seq + [c for lvl in levels[1:] for c in by_size
                                 if stage_of.get(id(c)) == lvl]
    reps = [c["representative"] for c in ordered]
    fixed = (0,) if cash is not None else ()
    stages = [[i for i, c in enumerate(ordered) if i not in fixed and stage_of.get(id(c)) == lvl]
              for lvl in levels]
    r2_caps = [cfg.span_max_r2, cfg.span_max_r2, cfg.span_max_r2_granular,
               cfg.span_max_r2, cfg.span_max_r2]
    decisions = stats.select_distinct(r_df[reps].to_numpy(), stages, fixed=fixed,
                                      max_r2=r2_caps,
                                      min_resid_vol=cfg.span_min_resid_vol,
                                      max_total_weight=cfg.span_max_total_weight,
                                      max_regressors=cfg.span_max_regressors)
    exposures, spanned = [], []
    for i, c in enumerate(ordered):
        dec = decisions[i]
        rep = c["representative"]
        rec = {
            **c,
            "list_level": "core" if i in fixed else levels[dec.stage - 1],
            "name": scr.at[rep, "name"],
            "expense_ratio_pct": _f(scr.at[rep, "expense_ratio_pct"]),
            "dollar_volume": _f(scr.at[rep, "dollar_volume"]),
            "vol": float(vol[rep]),
            "span_r2": round(float(dec.r2), 4),
            "span_resid_vol": round(float(dec.resid_vol), 4),
            "explained_by": [(reps[j], round(w, 3)) for j, w in dec.explained_by],
        }
        (exposures if dec.kept else spanned).append(rec)

    # funnel ------------------------------------------------------------------
    reasons = scr["reason"].fillna("eligible").value_counts()
    return {
        "as_of": str(as_of.date()),
        "built_at": dt.datetime.now().isoformat(timespec="seconds"),
        "config": asdict(cfg),
        "data": {
            "source": "Yahoo Finance via yfinance (screener, Ticker.info, daily prices)",
            "catalogue_date": str(inputs.catalogue_date.date()),
            "prices_through": str(adj.index.max().date()),
            "window": [str(start.date()), str(as_of.date())],
            "current_values_applied": bool(apply_current),
        },
        "funnel": {
            "catalogue_etfs": inputs.n_catalogue,
            "downloaded (net assets >= $50M today)": int(len(funds)),
            "eligible": len(eligible),
            "with full window": len(syms),
            "near_copy_clusters": len(clusters),
            **{f"list_{lvl}": sum(e["list_level"] == lvl for e in exposures) for lvl in levels},
        },
        "reasons": {str(k): int(v) for k, v in reasons.items()},
        "cash": cash["representative"] if cash is not None else None,
        "exposures": exposures,
        "spanned": spanned,
        "screen": scr,          # DataFrame; dropped by save()
    }


def multi_asset_check(result: dict, inputs: Inputs, top: int = 12) -> list[dict]:
    """Evidence for excluding allocation funds: how much of each one the kept
    core list reproduces over the same window."""
    scr = result["screen"]
    start, end = (pd.Timestamp(x) for x in result["data"]["window"])
    mix = scr[(scr["reason"] == "multi-asset mix of exposures already listed")]
    mix = mix.sort_values("net_assets", ascending=False).head(top)
    core = [e["representative"] for e in result["exposures"]
            if e["list_level"] == "core" and e["representative"] != result["cash"]]  # cash: not a regressor
    r_df = stats.weekly_returns(inputs.adj[core + mix.index.tolist()], start, end)
    out = []
    for sym in mix.index:
        if sym not in r_df:
            continue
        basis = [c for c in core if c in r_df]
        fit = stats.oos_span_fit(r_df[sym].to_numpy(), r_df[basis].to_numpy())
        w = sorted(((basis[i], round(float(x), 2)) for i, x in enumerate(fit.weights) if x > .03),
                   key=lambda t: -t[1])
        out.append({"symbol": sym, "name": scr.at[sym, "name"], "r2": round(fit.r2, 4),
                    "resid_vol": round(fit.resid_vol, 4), "weights": w})
    return out


def save(result: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"universe_{result['as_of']}.json"
    slim = {k: v for k, v in result.items() if k != "screen"}
    path.write_text(json.dumps(slim, indent=1, default=str))
    return path


__all__ = ["Config", "Inputs", "load_inputs", "build_universe", "multi_asset_check", "save"]
