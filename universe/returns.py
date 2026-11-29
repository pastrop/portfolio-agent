"""
Return history for an exposure: its near-copies' returns, longest-lived first.

The chain is the cluster's members, oldest first; each day takes the first
fund in the chain that has a return that day. Near-copies are, by
construction, >= 0.97 correlated at a similar volatility over the build
window, but only over that window. A younger fund may have followed a
different mandate before: SPYM (formerly SPLG) tracked another large-cap
index until 2017, with 2-5%/yr tracking error to SPY. The oldest member's
record is the most consistent history of the exposure; the representative
(cheapest liquid member) is what to buy today. Fee differences are a few bp.
"""

from __future__ import annotations

import pandas as pd


def exposure_returns(chain: list[str], adj: pd.DataFrame,
                     end: pd.Timestamp | None = None) -> pd.Series:
    """Daily simple returns for an exposure's history chain."""
    cols = [c for c in chain if c in adj.columns]
    if not cols:
        raise KeyError(f"none of {chain} in price data")
    px = adj[cols] if end is None else adj.loc[:end, cols]
    rets = (px / px.shift(1) - 1.0)
    combined = rets.bfill(axis=1).iloc[:, 0]
    return combined.dropna().rename(chain[0])


def monthly_returns(chain: list[str], adj: pd.DataFrame,
                    end: pd.Timestamp | None = None) -> pd.Series:
    daily = exposure_returns(chain, adj, end)
    return (1.0 + daily).resample("ME").prod() - 1.0
