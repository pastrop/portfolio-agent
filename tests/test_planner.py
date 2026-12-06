"""Household planner (H2) on fixed data: no network.

The same fixed returns, yields and fund weights as tests/test_household.py,
plus the four core funds the planner may buy (SPYM, IDEV, AGG, SGOV).  The
made-up example in review/HOUSEHOLD_PLAN.md section 3 must come out as the
household README describes: only BND is sold in the taxable account (a $6,000
loss), tax due now -$870, stocks 80.3% -> 40.2%, 2008 -15.0%, 2022 -13.4%,
yearly tax $1,571 -> $1,081.
"""
import json

import pytest

import test_household as th
from household import __main__ as cli
from household import classify, plan_report, planner, render, schema
from household.market import StaticMarket

META = {
    **th.META,
    "SPYM": dict(quote_type="ETF", name="State Street SPDR Portfolio S&P 500 ETF",
                 category="Large Blend", top_holdings=th.TOP_SP500, **{"yield": .011}),
    "IDEV": dict(quote_type="ETF", name="iShares Core MSCI International Developed Markets ETF",
                 category="Foreign Large Blend", **{"yield": .03}),
    "AGG": dict(quote_type="ETF", name="iShares Core US Aggregate Bond ETF",
                category="Intermediate Core Bond", **{"yield": .042}),
    "SGOV": dict(quote_type="ETF", name="iShares 0-3 Month Treasury Bond ETF",
                 category="Ultrashort Bond", **{"yield": .042}),
}
FIRST = {**th.FIRST, "SPYM": "2005-11-15", "IDEV": "2017-03-21", "SGOV": "2020-05-26",
         "JEPI": "2020-05-20"}


@pytest.fixture(scope="module")
def core():
    """The fund list's core choices, fixed so a new fund list can't change the tests."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(planner, "core_funds", lambda: dict(planner.CORE_FALLBACK))
        yield


@pytest.fixture(scope="module")
def market(core):
    return StaticMarket(META, th.make_prices(FIRST))


def plan(hh, market, **kw):
    return planner.make_plan(hh, market, today=th.TODAY, with_whatif=False, chains=th.CHAINS,
                             **kw)


def taxable(holdings, settings=None):
    """One taxable account.  The US/international split is off unless a test sets
    it, so the tests of sale order and tax see only the loss limit."""
    return schema.parse({"settings": {"limit": 0.15, "international_share": None,
                                      **(settings or {})},
                         "accounts": [{"name": "Taxable", "type": "taxable",
                                       "holdings": holdings}]}, today=th.TODAY)


@pytest.fixture(scope="module")
def example(market):
    return plan(schema.load(th.EXAMPLE, today=th.TODAY), market)


# --------------------------------------------------------------------------
# the plan's worked example
# --------------------------------------------------------------------------
def test_example_trades(example):
    got = sorted((t["account"], t["action"], t["symbol"], round(t["dollars"]))
                 for t in example["trades"])
    assert got == sorted([
        ("Brokerage", "sell", "BND", 50_000), ("Brokerage", "buy", "VOO", 49_800),
        ("401(k)", "sell", "VFIAX", 350_000), ("401(k)", "buy", "VBTLX", 350_000),
        ("Roth IRA", "sell", "QQQ", 150_000), ("Roth IRA", "buy", "SGOV", 149_937)])
    # rounding to whole shares leaves a little cash
    assert example["cash_left"] == pytest.approx({"Brokerage": 200.0, "Roth IRA": 63.0})


def test_example_tax_losses_and_mix(example):
    assert example["tax_now"] == pytest.approx(-870)        # $3,000 of loss at 29%
    assert example["net_gain"] == pytest.approx(-6000)
    assert example["loss_carried_forward"] == pytest.approx(3000)
    b, a = example["before"], example["after"]
    assert b["mix"]["stocks"]["your_share"] == pytest.approx(.803, abs=5e-4)
    assert a["mix"]["stocks"]["your_share"] == pytest.approx(.402, abs=5e-4)
    years = {y["year"]: y["your_money"] for y in a["years"]}
    assert years[2008] == pytest.approx(-.150, abs=5e-4)
    assert years[2022] == pytest.approx(-.134, abs=5e-4)
    assert all(y["your_money"] >= -.15 for y in a["years"] if y["judged"])
    assert (b["yearly_tax"], a["yearly_tax"]) == (pytest.approx(1571, abs=1),
                                                  pytest.approx(1081, abs=1))
    assert example["reachable"] and example["limit_used"] == .15


def test_example_follows_the_rules(example):
    trades = example["trades"]
    # the taxable account sells only the purchase with a loss: the tax-free
    # accounts make the rest of the change
    assert [(t["symbol"], t["gain"] < 0) for t in trades
            if t["type"] == "taxable" and t["action"] == "sell"] == [("BND", True)]
    # the 401(k) trades only menu funds; no individual stocks are bought
    assert {t["symbol"] for t in trades if t["account"] == "401(k)"} <= {
        "VFIAX", "VBTLX", "VTIAX", "VMFXX"}
    assert not [t for t in trades if t["action"] == "buy" and t["symbol"] in ("AAPL", "MSFT")]
    # nothing in BND's near-copy group is bought while its loss is taken
    assert not [t for t in trades if t["action"] == "buy" and t["symbol"] in ("AGG", "BND")]
    # "keep" holds, and every account's total stays the same
    rows = {r["account"]: r for r in example["accounts"]}
    assert {h["symbol"]: h["after"] for h in rows["Brokerage"]["holdings"]}["VUSXX"] >= 50_000
    for r in example["accounts"]:
        assert sum(h["after"] for h in r["holdings"]) == pytest.approx(
            sum(h["before"] for h in r["holdings"]), abs=.01)


def test_example_wash_sales_and_new_money(example):
    (w,) = example["wash_sales"]
    assert w["sold"] == ["BND"] and w["loss"] == pytest.approx(6000)
    assert w["dont_buy"] == ["AGG", "BND"] and w["until"] == "2027-01-05"
    # VBTLX is the same fund as BND in another share class; the planner can't
    # tell yet, so it asks you to check
    assert w["check"] == ["VBTLX in 401(k)"]
    assert example["contributions"] == [{"account": "401(k)", "amount": 2000.0,
                                         "every": "month", "now": "VFIAX",
                                         "split": {"VBTLX": 2000.0}}]


def test_example_other_stock_returns(example):
    s5, s9 = example["sensitivity"]
    assert s5["stocks_share"] == pytest.approx(.402, abs=5e-4)
    assert s5["tax_now"] == pytest.approx(-870)
    # at 9% a year, selling $100,000 of stocks with gains in the taxable account pays
    assert s9["stocks_share"] == pytest.approx(.479, abs=5e-4)
    assert s9["tax_now"] == pytest.approx(17_000, abs=1)
    assert s9["taxable_stocks_sold"] == pytest.approx(100_000, abs=1)


def test_example_report(example, tmp_path):
    text = plan_report.markdown(example)
    assert "| Sell | BND | 2021-08-02 | 625 | $50,000 | -$6,000 |" in text
    assert "Tax due now: **-$870**" in text
    assert "2008 -32.2% → -15.0%" in text
    assert "Check VBTLX in 401(k) before buying it" in text
    assert "$2,000 to VBTLX (now it goes to VFIAX)" in text
    md, js = render.write(example, str(tmp_path), "household_plan", text)
    with open(js) as f:
        assert json.load(f)["tax_now"] == pytest.approx(-870)
    with open(md) as f:
        assert f.read() == text


def test_same_holding_groups():
    g = planner.same_holding_groups(th.CHAINS)
    assert g["VOO"] == g["SPY"] == g["IVV"] == "IVV"
    assert g["BND"] == g["AGG"] == "AGG"
    assert g["QQQ"] == "QQQ"


# --------------------------------------------------------------------------
# rules
# --------------------------------------------------------------------------
LOTS = [{"date": "2010-01-04", "shares": 250, "cost": 75000},    # large gain
        {"date": "2020-03-02", "shares": 50, "cost": 27000},     # $3,000 gain, long-term
        {"date": "2026-09-01", "shares": 50, "cost": 27000},     # $3,000 gain, short-term
        {"date": "2022-01-03", "shares": 50, "cost": 35000}]     # $5,000 loss


def test_purchases_sold_in_order_of_tax(market):
    hh = taxable([{"symbol": "VOO", "price": 600, "lots": LOTS},
                  {"symbol": "SHV", "price": 100,
                   "lots": [{"date": "2015-06-01", "shares": 800, "cost": 80000}]}])
    res = plan(hh, market)
    sold = {t["date"]: t["shares"] for t in res["trades"]
            if t["action"] == "sell" and t["symbol"] == "VOO"}
    assert sold["2022-01-03"] == 50                  # the loss first, all of it
    assert sold["2020-03-02"] == 50                  # then the gain taxed at 20%
    assert 0 < sold["2026-09-01"] < 50               # the same gain at 29%: only part
    assert "2010-01-04" not in sold                  # the large gain is kept
    assert res["reachable"]
    assert all(y["your_money"] >= -.15 for y in res["after"]["years"] if y["judged"])


def test_tax_budget(market):
    hh = taxable([{"symbol": "VOO", "price": 600,
                   "lots": [{"date": "2010-01-04", "shares": 400, "cost": 120000}]}])
    free = plan(hh, market)
    assert free["reachable"] and free["tax_now"] == pytest.approx(11_880, abs=1)
    res = plan(hh, market, tax_budget=5000)
    assert 0 < res["tax_now"] <= 5000                # rounding never goes over the budget
    assert not res["reachable"]
    alt = {x["tax_budget"]: x for x in res["alternatives"]}
    assert alt[0.0]["tax_now"] == pytest.approx(0, abs=1) and not alt[0.0]["within"]
    assert alt[None]["within"] and alt[None]["tax_now"] > 5000
    text = plan_report.markdown(res)
    assert "can't be reached with these rules" in text
    assert "## Tax limits side by side" in text


def test_company_cap(market):
    hh = schema.load(th.EXAMPLE, today=th.TODAY)
    hh.settings.company_cap = .12
    res = plan(hh, market)
    top = res["after"]["companies"][0]
    assert top["company"] == "AAPL" and top["share"] <= .12 + 1e-6
    # AAPL is held directly only in the taxable account, so some is sold there
    assert [t["symbol"] for t in res["trades"]
            if t["action"] == "sell" and t["symbol"] == "AAPL"] == ["AAPL"]


def test_holding_without_purchases_is_not_sold(market):
    hh = schema.parse({"settings": {"limit": .15}, "accounts": [
        {"name": "Taxable", "type": "taxable",
         "holdings": [{"symbol": "VOO", "shares": 400, "price": 600}]},
        {"name": "Roth", "type": "roth", "holdings": [{"symbol": "QQQ", "shares": 250,
                                                       "price": 600}]}]}, today=th.TODAY)
    res = plan(hh, market)
    assert not [t for t in res["trades"] if t["account"] == "Taxable"]
    assert [x["symbol"] for x in res["left_as_is"]] == ["VOO"]
    assert "no purchases listed" in res["left_as_is"][0]["why"]


def test_cli_plan(tmp_path, market, monkeypatch, capsys):
    monkeypatch.setattr("household.market.YahooMarket", lambda refresh=False: market)
    monkeypatch.setattr(classify, "near_copy_chains", lambda: th.CHAINS)
    assert cli.main(["plan", th.EXAMPLE, "--out", str(tmp_path), "--no-whatif"]) == 0
    out = capsys.readouterr().out
    assert "6 trades. Tax due now -$870; yearly tax $1,571 -> $1,081." in out
    assert "2008: -32.2% -> -15.0%" in out
    assert (tmp_path / "household_plan.md").exists()
    assert json.loads((tmp_path / "household_plan.json").read_text())["trades"]


# --------------------------------------------------------------------------
# fund offers, the US/international split, 401(k)s without a menu, your own
# loss limit, and the report's reasons
# --------------------------------------------------------------------------
def two_accounts(taxable_holdings, roth_holdings, settings=None, keep=()):
    return schema.parse({"settings": {"limit": 0.15, **(settings or {})},
                         "accounts": [{"name": "Taxable", "type": "taxable",
                                       "holdings": taxable_holdings},
                                      {"name": "Roth", "type": "roth",
                                       "holdings": roth_holdings}],
                         "keep": list(keep)}, today=th.TODAY)


def jepi(cost):
    """$114,000 of JEPI bought in 2023 for ``cost``, and $50,000 of cash."""
    return [{"symbol": "JEPI", "price": 57,
             "lots": [{"date": "2023-03-01", "shares": 2000, "cost": cost}]},
            {"symbol": "VUSXX", "shares": 50000}]


ROTH_VOO = [{"symbol": "VOO", "shares": 250, "price": 600}]


def buys(res, account=None):
    return {t["symbol"] for t in res["trades"]
            if t["action"] == "buy" and account in (None, t["account"])}


def test_option_income_fund_does_not_stand_in_for_the_sp500_fund(market):
    res = plan(two_accounts(jepi(110_000), ROTH_VOO), market)
    # JEPI is a "Derivative Income" fund, not "Large Blend" like SPYM: the taxable
    # account is offered SPYM, and JEPI is only kept or sold
    assert "SPYM" in buys(res, "Taxable") and "JEPI" not in buys(res)
    (t,) = [t for t in res["trades"] if t["symbol"] == "JEPI"]
    assert t["action"] == "sell" and t["reason"] == (
        "its payouts are taxed every year: after tax it grows about 4.7% a year here, "
        "against 6.8% for SPYM; $800 of tax on a long-term gain of $4,000")


def test_international_share_stays_where_you_set_it(market):
    res = plan(two_accounts(jepi(110_000), ROTH_VOO), market)
    assert res["international"]["before"] == 0
    assert .25 - 1e-3 <= res["international"]["after"] <= .35 + 1e-3
    half = plan(two_accounts(jepi(110_000), ROTH_VOO, {"international_share": .5}), market)
    assert .45 - 1e-3 <= half["international"]["after"] <= .55 + 1e-3
    # without the rule every stock fund returns the same 7%, so the past years pick
    # the mix: here no international stocks at all
    off = plan(two_accounts(jepi(110_000), ROTH_VOO, {"international_share": None}), market)
    assert off["international"]["after"] == pytest.approx(0, abs=1e-6)
    assert "International stocks, as a share of your stocks:** 0.0% → 25.0%" in \
        plan_report.markdown(res)


@pytest.mark.parametrize("type_, name, employer", [
    ("401k", "Work", True), ("traditional", "My 401(k)", True), ("traditional", "403b", True),
    ("traditional", "457 plan", True), ("traditional", "TSP", True),
    ("roth", "Roth 401k", True), ("traditional", "IRA", False), ("roth", "Roth IRA", False),
    ("taxable", "Brokerage", False)])
def test_employer_plan_from_type_or_name(type_, name, employer):
    assert schema.employer_plan(type_, name) is employer


def test_employer_plan_without_menu_buys_only_its_own_funds(market):
    hh = schema.parse({"settings": {"limit": .15}, "accounts": [
        {"name": "Work 401k", "type": "traditional",
         "holdings": [{"symbol": "VFIAX", "shares": 400, "price": 700},
                      {"symbol": "VMFXX", "shares": 20000}]},
        {"name": "IRA", "type": "traditional",
         "holdings": [{"symbol": "QQQ", "shares": 300, "price": 600}]}]}, today=th.TODAY)
    assert [a.employer_plan for a in hh.accounts] == [True, False]
    res = plan(hh, market)
    assert {t["symbol"] for t in res["trades"] if t["account"] == "Work 401k"} <= {
        "VFIAX", "VMFXX"}
    # an IRA without a menu still gets the core funds
    assert "IDEV" in buys(res, "IRA") and buys(res, "IRA") <= set(planner.CORE_FALLBACK.values())
    assert res["menu_missing"] == [{"account": "Work 401k", "funds": ["VFIAX", "VMFXX"]}]
    assert "**Work 401k has no fund menu in the household file**" in plan_report.markdown(res)


def test_plan_needs_your_loss_limit(market, tmp_path, monkeypatch, capsys):
    doc = {"accounts": [{"name": "Roth", "type": "roth",
                         "holdings": [{"symbol": "QQQ", "shares": 250, "price": 600}]}]}
    hh = schema.parse(doc, today=th.TODAY)
    assert not hh.limit_given
    with pytest.raises(planner.PlanError, match="set your loss limit first"):
        plan(hh, market)
    path = tmp_path / "household.json"
    path.write_text(json.dumps(doc))
    monkeypatch.setattr("household.market.YahooMarket", lambda refresh=False: market)
    monkeypatch.setattr(classify, "near_copy_chains", lambda: th.CHAINS)
    assert cli.main(["plan", str(path), "--out", str(tmp_path), "--no-whatif"]) == 1
    assert "set your loss limit first" in capsys.readouterr().err
    assert cli.main(["plan", str(path), "--out", str(tmp_path), "--no-whatif",
                     "--limit", "0.1"]) == 0
    assert json.loads((tmp_path / "household_plan.json").read_text())["limit"] == .1


def test_template_leaves_the_limit_to_you(tmp_path):
    p = str(tmp_path / "household.json")
    schema.write_template(p)
    with open(p) as f:
        raw = json.load(f)
    assert raw["settings"]["limit"] is None and raw["settings"]["international_share"] == .3
    hh = schema.load(p, today=th.TODAY)
    assert not hh.limit_given and hh.settings.international_share == .3


def test_other_loss_limits(example):
    rows = example["limit_table"]
    assert [r["limit"] for r in rows] == [.05, .10, .15, .20]
    assert [r["yours"] for r in rows] == [False, False, True, False]
    for key in ("stocks_share", "expected_gain"):
        assert [r[key] for r in rows] == sorted(r[key] for r in rows)
    assert all(r["worst"] >= -r["limit"] - 1e-6 for r in rows)
    # your row is the plan itself
    mine = rows[2]
    assert mine["expected_gain"] == pytest.approx(example["expected_gain"]["after"])
    assert mine["tax_now"] == pytest.approx(example["tax_now"])
    text = plan_report.markdown(example)
    assert "| 15% (yours) | 40.2% | -15.0% (2008) | -$130,371 | $45,140 | -$870 |" in text
    assert "Expected gain a year on your money:** $54,419 → $45,140" in text


def test_limit_between_the_table_rows(market):
    hh = schema.load(th.EXAMPLE, today=th.TODAY)
    hh.settings.limit = .12
    res = plan(hh, market)
    assert [(r["limit"], r["yours"]) for r in res["limit_table"]] == [
        (.05, False), (.10, False), (.12, True), (.15, False), (.20, False)]


def test_sold_for_its_past_losses_and_keep(market):
    roth_aapl = [{"symbol": "AAPL", "shares": 400, "price": 250}]
    cash = [{"symbol": "VUSXX", "shares": 100000}]
    res = plan(two_accounts(cash, roth_aapl), market)
    (t,) = [t for t in res["trades"] if t["symbol"] == "AAPL"]
    assert t["reason"].startswith("fell 57% in 2008, against 37% for SPYM: without it the "
                                  "household can hold more stocks within the loss limit")
    assert 'list it under "keep"' in t["reason"]
    kept = plan(two_accounts(cash, roth_aapl, keep=[
        {"account": "Roth", "symbol": "AAPL", "at_least": 100_000}]), market)
    assert not [t for t in kept["trades"] if t["symbol"] == "AAPL"]


def test_wash_sale_check_only_for_the_same_category(market):
    res = plan(two_accounts(jepi(130_000), ROTH_VOO), market)
    (w,) = res["wash_sales"]
    # SPYM is bought in the same account, but it isn't an option-income fund
    assert w["sold"] == ["JEPI"] and w["check"] == []
    assert "SPYM" in buys(res, "Taxable")


def test_smallest_purchase_is_flat(market, monkeypatch):
    # with $60,000 as the smallest purchase, the Brokerage can't buy the $49,800 of
    # VOO it buys at $1,000, even though $60,000 is 16% of the account
    monkeypatch.setattr(planner, "MIN_TRADE", 60_000)
    res = plan(schema.load(th.EXAMPLE, today=th.TODAY), market)
    bought = [t for t in res["trades"] if t["action"] == "buy"]
    assert all(t["dollars"] > 60_000 - t["dollars"] / t["shares"] - 1e-6 for t in bought)
    assert {t["symbol"]: round(t["dollars"]) for t in bought}["VOO"] == 60_000


def test_cash_in_the_account_is_spent_not_traded(market):
    holdings = jepi(110_000) + [{"symbol": "CASH", "value": 2500}]
    res = plan(two_accounts(holdings, ROTH_VOO), market)
    assert [t["dollars"] for t in res["trades"] if t["symbol"] == "CASH"] == [2500]
    text = plan_report.markdown(res)
    assert "| Sell | CASH |" not in text
    assert "The purchases also use the $2,500 of cash already in this account." in text
    n = len(plan_report.real_trades(res["trades"]))
    assert n == len(res["trades"]) - 1 and f"- **{n} trades in 2 accounts.**" in text
