"""
Return history for an exposure: the representative's own returns, extended
backwards with its near-copies' returns before it launched.

The chain is ``[representative, oldest copy, next oldest, ...]``; each day
takes the first fund in the chain that has a return that day.  Near-copies
are, by construction, >= 0.97 correlated at a similar volatility over the
build window, so the older fund is a reasonable stand-in for earlier years.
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
