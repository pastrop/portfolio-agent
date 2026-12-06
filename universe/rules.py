"""
Eligibility rules: which funds may enter the clustering at a given date.

Point-in-time where the data allows it:
  * history    first price on or before ``as_of - min_history_years``
  * liquidity  median daily dollar volume over the ``liquidity_days``
               trading days up to ``as_of``
Today's values (documented look-ahead, applied only to current builds):
  * net assets, expense ratio, category

Every fund gets exactly one ``reason`` (the first rule it fails) or None.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

from universe.categories import EXCLUDE, classify

# High-precision name patterns; the category rule catches most of these first.
LEVERAGE_NAME = re.compile(
    r"(?i)\b\d+(?:\.\d+)?x\b"                    # 2X, 3x, 1.5X, -1x
    r"|^proshares (?:ultra|ultrapro|ultrashort|short)\b"
    r"|\binverse\b|\bdaily target\b|\bleveraged\b|\bbear\b|\bbull\b"
)
ETN_NAME = re.compile(r"(?i)\bETNs?\b|exchange[- ]traded notes?")
OTC_EXCHANGES = frozenset({"PNK", "OQB", "OQX"})


@dataclass(frozen=True)
class Rules:
    min_history_years: float = 3.0
    liquidity_days: int = 126
    min_dollar_volume: float = 5e6        # $/day, median
    min_net_assets: float = 1e8           # today's value
    max_expense_ratio_pct: float = 1.0    # today's value, in percent
    exclude_etn: bool = True


def first_valid_dates(adj: pd.DataFrame) -> pd.Series:
    has = adj.notna()
    first = has.idxmax()
    return first.where(has.any())


def screen(funds: pd.DataFrame, adj: pd.DataFrame, dv: pd.DataFrame,
           as_of: pd.Timestamp, rules: Rules, tiers: tuple[str, ...],
           apply_current_values: bool,
           first_dates: pd.Series | None = None) -> pd.DataFrame:
    """Apply the rules to ``funds`` (index = symbol; columns name, exchange,
    net_assets, expense_ratio_pct, category, legal_type).

    Returns one row per fund with the point-in-time stats, tier, asset class
    and ``reason`` (None = eligible).
    """
    as_of = pd.Timestamp(as_of)
    first = (first_dates if first_dates is not None else first_valid_dates(adj))
    first = first.reindex(funds.index)
    liq = dv.loc[:as_of].tail(rules.liquidity_days).median().reindex(funds.index)
    cutoff = as_of - pd.DateOffset(years=rules.min_history_years)  # type: ignore[arg-type]

    tier_class = [classify(c if isinstance(c, str) else None, n if isinstance(n, str) else None)
                  for c, n in zip(funds["category"], funds["name"])]
    out = pd.DataFrame({
        "name": funds["name"],
        "category": funds["category"],
        "tier": [t for t, _ in tier_class],
        "asset_class": [a for _, a in tier_class],
        "first_date": first,
        "dollar_volume": liq,
        "net_assets": funds["net_assets"],
        "expense_ratio_pct": funds["expense_ratio_pct"],
    }, index=funds.index)

    names = funds["name"].fillna("").astype(str)
    legal = funds.get("legal_type", pd.Series("", index=funds.index)).fillna("").astype(str)
    reason = pd.Series(None, index=funds.index, dtype=object)

    def mark(mask: pd.Series, why) -> None:
        m = mask.fillna(False).astype(bool) & reason.isna()
        if isinstance(why, pd.Series):
            reason[m] = why[m]
        else:
            reason[m] = why

    mark(funds["exchange"].isin(OTC_EXCHANGES), "otc listing")
    mark(first.isna(), "no price history")
    mark(first > cutoff, f"under {rules.min_history_years:g}y of history")
    mark(liq.isna() | (liq < rules.min_dollar_volume), "illiquid")
    mark(out["tier"] == EXCLUDE, out["asset_class"].astype(str))
    mark(names.str.contains(LEVERAGE_NAME), "leveraged/inverse (name)")
    if rules.exclude_etn:
        mark(names.str.contains(ETN_NAME) | legal.str.contains("Note", case=False), "ETN")
    mark(out["tier"] == "unclassified", "unclassified: " + out["asset_class"].astype(str))
    if apply_current_values:
        mark(out["net_assets"].isna() | (out["net_assets"] < rules.min_net_assets), "small fund")
        mark(out["expense_ratio_pct"] > rules.max_expense_ratio_pct, "expensive")
    mark(~out["tier"].isin(tiers), "tier not requested")
    out["reason"] = reason
    return out
