import numpy as np
import pandas as pd
import pytest

from universe import returns
from universe.categories import classify
from universe.rules import ETN_NAME, LEVERAGE_NAME, Rules, screen


@pytest.mark.parametrize("name", [
    "ProShares Ultra QQQ",
    "ProShares UltraPro Short QQQ",
    "ProShares Short S&P500",
    "Direxion Daily Semiconductor Bull 3X Shares",
    "Direxion Daily S&P 500 Bear 1X Shares",
    "GraniteShares 2x Long NVDA Daily ETF",
    "Tradr 1.5X Long SPY Weekly ETF",
    "Defiance Daily Target 2X Long MSTR ETF",
])
def test_leveraged_and_inverse_names_are_caught(name):
    assert LEVERAGE_NAME.search(name)


@pytest.mark.parametrize("name", [
    "JPMorgan Ultra-Short Income ETF",
    "iShares Short Treasury Bond ETF",
    "Vanguard Short-Term Bond ETF",
    "Schwab Short-Term U.S. Treasury ETF",
    "Invesco BulletShares 2027 Corporate Bond ETF",
    "SPDR Bloomberg 1-3 Month T-Bill ETF",
    "Global X Uranium ETF",
    "ProShares S&P 500 Dividend Aristocrats ETF",
])
def test_ordinary_funds_are_not_flagged_as_leveraged(name):
    assert not LEVERAGE_NAME.search(name)


def test_etn_names():
    assert ETN_NAME.search("iPath Series B S&P 500 VIX Short-Term Futures ETN")
    assert not ETN_NAME.search("iShares MSCI Emerging Markets ETF")


@pytest.mark.parametrize("category,name,expected_tier,expected_class", [
    ("Large Blend", "Vanguard Total Stock Market ETF", "core", "us_equity"),
    ("Systematic Trend", "iMGP DBi Managed Futures Strategy ETF", "core", "managed_futures"),
    ("Commodities Focused", "SPDR Gold Shares", "core", "gold"),
    ("Commodities Focused", "United States Oil Fund", "granular", "commodity_single"),
    ("Technology", "Technology Select Sector SPDR", "granular", "sector_equity"),
    ("Large Growth", "Vanguard Growth ETF", "extended", "us_equity_style"),
    ("Muni National Interm", "iShares National Muni Bond ETF", "muni", "muni"),
])
def test_classify_known(category, name, expected_tier, expected_class):
    assert classify(category, name) == (expected_tier, expected_class)


@pytest.mark.parametrize("category", [
    "Trading--Leveraged Equity", "Trading - Leveraged/Inverse Commodities",
    "Moderate Allocation", "Target-Date 2045", "Derivative Income", "Defined Outcome",
])
def test_classify_excluded(category):
    assert classify(category, "x")[0] == "exclude"


def test_classify_unknown_is_unclassified():
    assert classify(None)[0] == "unclassified"
    assert classify("Some New Category")[0] == "unclassified"


def _toy():
    idx = pd.bdate_range("2015-01-01", "2024-12-31")
    adj = pd.DataFrame(index=idx, columns=["OLD", "YOUNG", "LATE_LIQUID", "LEV", "MIX"], dtype=float)
    adj[:] = 100.0
    adj.loc[:"2022-06-30", "YOUNG"] = np.nan                  # launched mid-2022
    dv = pd.DataFrame(50e6, index=idx, columns=adj.columns)
    dv.loc[:"2023-12-31", "LATE_LIQUID"] = 1e6                 # liquid only from 2024
    funds = pd.DataFrame({
        "name": ["Old Broad Fund", "Young Fund", "Late Liquid Fund", "Daily 3X Bull", "Balanced"],
        "exchange": "PCX",
        "net_assets": 5e9,
        "expense_ratio_pct": 0.05,
        "category": ["Large Blend", "Large Blend", "Large Blend", "Large Blend", "Moderate Allocation"],
    }, index=adj.columns)
    return funds, adj, dv


def test_screen_is_point_in_time():
    funds, adj, dv = _toy()
    tiers = ("core", "extended", "granular")
    early = screen(funds, adj, dv, pd.Timestamp("2023-06-30"), Rules(), tiers, False)
    assert pd.isna(early.loc["OLD", "reason"])
    assert early.loc["YOUNG", "reason"].startswith("under 3y")
    assert early.loc["LATE_LIQUID", "reason"] == "illiquid"
    assert early.loc["LEV", "reason"] == "leveraged/inverse (name)"
    assert early.loc["MIX", "reason"].startswith("multi-asset")
    late = screen(funds, adj, dv, pd.Timestamp("2024-12-31"), Rules(), tiers, False)
    assert pd.isna(late.loc["LATE_LIQUID", "reason"])
    assert late.loc["YOUNG", "reason"].startswith("under 3y")      # 2.5 years at end-2024


def test_current_values_only_when_asked():
    funds, adj, dv = _toy()
    funds.loc["OLD", "net_assets"] = 1e7
    tiers = ("core",)
    assert pd.isna(screen(funds, adj, dv, pd.Timestamp("2024-12-31"), Rules(), tiers, False).loc["OLD", "reason"])
    assert screen(funds, adj, dv, pd.Timestamp("2024-12-31"), Rules(), tiers, True).loc["OLD", "reason"] == "small fund"


def test_history_chain_splices_older_copy_before_launch():
    idx = pd.bdate_range("2020-01-01", "2020-01-10")
    adj = pd.DataFrame({"NEW": [np.nan] * 4 + [10, 11, 12, 13], "OLD": [100, 101, 102, 103, 104, 105, 106, 107]},
                       index=idx, dtype=float)
    r = returns.exposure_returns(["NEW", "OLD"], adj)
    assert r.iloc[0] == pytest.approx(101 / 100 - 1)              # OLD before NEW exists
    assert r.loc[idx[5]] == pytest.approx(11 / 10 - 1)            # NEW once it has a return
    assert len(r) == len(idx) - 1
