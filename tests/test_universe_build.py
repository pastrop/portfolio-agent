"""End-to-end build on synthetic funds: no network, no cache."""

import numpy as np
import pandas as pd
import pytest

from universe import build, report


@pytest.fixture(scope="module")
def inputs():
    rng = np.random.default_rng(7)
    idx = pd.bdate_range("2020-01-01", "2024-12-31")
    n = len(idx)
    eq, intl, bond, curve, gold = (rng.normal(0, s, n) for s in (.010, .008, .003, .004, .009))

    def noise(s):
        return rng.normal(0, s, n)

    rets = {
        "TB1": 2e-4 + noise(1e-5), "TB2": 2e-4 + noise(1e-5),           # T-bill funds
        "SPX1": eq + noise(2e-4), "SPX2": eq + noise(2e-4), "SPX3": eq + noise(2e-4),
        "INTL": .7 * eq + intl,
        "BND1": bond + noise(1e-4), "BND2": bond + noise(1e-4),
        "LONGT": 2.5 * bond + curve,
        "GOLD": gold,
        "BAL": .6 * eq + .4 * bond + noise(1e-4),                       # allocation fund
        "GROW": eq + noise(.004),                                       # style tilt
        "TECH": 1.2 * eq + noise(.006),                                 # sector
        "LEV3": 3 * eq,                                                 # leveraged
    }
    adj = pd.DataFrame({k: 100 * np.cumprod(1 + v) for k, v in rets.items()}, index=idx)
    adj.loc[:"2023-06-30", "SPX3"] = np.nan          # young clone: not eligible at end-2024
    adj.loc[:"2020-06-30", "SPX2"] = np.nan          # cheapest clone launched after SPX1
    dv = pd.DataFrame(100e6, index=idx, columns=adj.columns)
    cats = {"TB1": "Ultrashort Bond", "TB2": "Ultrashort Bond", "SPX1": "Large Blend",
            "SPX2": "Large Blend", "SPX3": "Large Blend", "INTL": "Foreign Large Blend",
            "BND1": "Intermediate Core Bond", "BND2": "Intermediate Core Bond",
            "LONGT": "Long Government", "GOLD": "Commodities Focused",
            "BAL": "Moderate Allocation", "GROW": "Large Growth", "TECH": "Technology",
            "LEV3": "Trading--Leveraged Equity"}
    names = {k: f"{k} Fund" for k in cats} | {"GOLD": "Gold Trust", "LEV3": "Daily 3X Bull"}
    er = {k: .10 for k in cats} | {"SPX2": .03, "TB2": .07, "BND1": .03}
    funds = pd.DataFrame({
        "name": pd.Series(names), "exchange": "PCX", "net_assets": 1e10,
        "expense_ratio_pct": pd.Series(er), "category": pd.Series(cats), "legal_type": None,
    })
    dv["SPX1"] = 500e6                                      # most-traded equity fund
    return build.Inputs(funds=funds, adj=adj, dv=dv, first=adj.notna().idxmax(),
                        catalogue_date=pd.Timestamp("2025-01-02"), n_catalogue=len(funds),
                        n_downloaded=len(funds))


@pytest.fixture(scope="module")
def result(inputs):
    return build.build_universe("2024-12-31", inputs=inputs)


def _level(result, level):
    return [e["representative"] for e in result["exposures"] if e["list_level"] == level]


def test_core_list(result):
    # cash first, then one per asset class in CORE_ORDER (broadest first)
    assert _level(result, "core") == ["TB2", "SPX2", "INTL", "BND1", "LONGT", "GOLD"]
    tb1 = next(s for s in result["spanned"] if s["representative"] == "TB1")
    assert tb1["span_resid_vol"] < .01                      # second T-bill fund: cash-like


def test_near_copies_collapse_to_cheapest_and_chain_history(result):
    spx = next(e for e in result["exposures"] if e["representative"] == "SPX2")
    assert set(spx["members"]) == {"SPX1", "SPX2"}          # SPX3 too young to be eligible
    assert spx["history_chain"] == ["SPX1", "SPX2"]          # history: oldest copy first
    assert spx["history_start"] == "2020-01-01"
    assert spx["min_pair_corr"] > .99


def test_tilts_land_in_outer_lists_and_lists_are_nested(result):
    assert _level(result, "extended") == ["GROW"]
    assert _level(result, "granular") == ["TECH"]


def test_exclusions_have_reasons(result):
    reason = result["screen"]["reason"]
    assert reason["BAL"].startswith("multi-asset")
    assert reason["LEV3"] == "leveraged/inverse trading product"
    assert reason["SPX3"].startswith("under 3y")


def test_multi_asset_evidence_and_report(result, inputs):
    multi = build.multi_asset_check(result, inputs)
    bal = next(m for m in multi if m["symbol"] == "BAL")
    assert bal["r2"] > .99
    assert dict(bal["weights"]) == pytest.approx({"SPX2": .6, "BND1": .4}, abs=.05)
    md = report.render(result, multi)
    assert "## Core list (6)" in md and "BAL" in md


def test_past_build_skips_current_values(inputs):
    res = build.build_universe("2023-09-29", inputs=inputs)    # > 400 days before catalogue
    assert res["data"]["current_values_applied"] is False
