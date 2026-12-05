"""Engine (Phase A) on synthetic data: no network, no cache."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
import pytest

from engine import scoreboard, walkforward
from engine.data import CASH, CASH_CHAIN, Data, last_complete_month, to_monthly
from engine.loss import CALENDAR, ROLLING, check, worst_many
from engine.methods import Decision, Fixed, InverseVol, Method, NaiveOptimizer, StockBills
from engine.spec import Spec
from engine.view import LookAheadError, NotReady, View

LIST_DATE = "2004-12-31"


def make_data(n=180, start="2000-01-31", seed=0) -> Data:
    """15 years of monthly returns. STK/BND are the ETFs the pipeline lists from
    2004-12-31; VFINX/VBMFX are their long-history stand-ins; T-bills via ^IRX."""
    idx = pd.date_range(start, periods=n, freq="ME")
    rng = np.random.default_rng(seed)
    stock = rng.normal(0.007, 0.045, n)
    bond = rng.normal(0.003, 0.010, n)
    m = pd.DataFrame({
        "STK": stock + rng.normal(0, 1e-4, n), "VFINX": stock,
        "BND": bond + rng.normal(0, 1e-4, n), "VBMFX": bond,
        "TILT": stock * 1.1 + rng.normal(0, 0.01, n),
        "^IRX": np.full(n, 0.002),
    }, index=idx)
    m.loc[:"2002-12-31", ["STK", "BND"]] = np.nan          # ETFs launch in 2003
    m.loc[:"2001-12-31", "TILT"] = np.nan
    lists = [{"as_of": LIST_DATE, "cash": None,
              "core": ["STK", "BND"], "core_classes": ["us_equity", "us_bond_core"],
              "chains": {"STK": ["STK"], "BND": ["BND"], "TILT": ["TILT"]},
              "lists": {"core": ["STK", "BND"], "extended": ["TILT"], "granular": []}}]
    return Data(monthly=m, lists=lists, end=idx[-1])


@pytest.fixture(scope="module")
def data():
    return make_data()


# --- data -------------------------------------------------------------------
def test_chain_takes_first_ticker_with_data(data):
    s = data.series(data.resolve("us_equity", "2010-12-31"))
    assert data.resolve("us_equity", "2010-12-31") == ("STK", "VFINX")
    assert s.loc["2001-06-30"] == data.monthly.loc["2001-06-30", "VFINX"]   # before the ETF
    assert s.loc["2008-06-30"] == data.monthly.loc["2008-06-30", "STK"]
    assert [p[0] for p in data.provenance(("STK", "VFINX"))] == ["STK", "VFINX"]


def test_keys_resolve_by_kind(data):
    assert data.resolve(CASH, "2001-01-31") == CASH_CHAIN
    assert data.resolve("ref:SPY_PUT_SPREAD", "2010-01-31") == CASH_CHAIN     # options -> cash
    assert data.resolve("ref:VTI", "2010-01-31")[-1] == "VFINX"
    assert data.resolve("TILT", "2010-01-31") == ("TILT",)                     # no stand-in
    # before the first list, a class still resolves (earliest list naming it + stand-in)
    assert data.resolve("us_equity", "2001-01-31") == ("STK", "VFINX")


def test_menu_is_point_in_time(data):
    assert data.menu("2004-11-30") is None
    assert data.menu("2004-12-31") == ["us_equity", "us_bond_core"]
    assert data.menu("2009-12-31", ("core", "extended")) == ["us_equity", "us_bond_core", "TILT"]


def test_tbill_yield_becomes_next_month_return():
    idx = pd.bdate_range("2020-01-01", "2020-04-30")
    m = to_monthly(pd.DataFrame({"^IRX": 5.0, "X": np.linspace(100, 110, len(idx))}, index=idx))
    bey = 365 * .05 / (360 - 91 * .05)
    assert np.isnan(m["^IRX"].iloc[0])
    assert m["^IRX"].iloc[1] == pytest.approx(bey / 12)


def test_last_complete_month():
    assert last_complete_month(pd.Timestamp("2026-11-27")) == pd.Timestamp("2026-10-31")
    assert last_complete_month(pd.Timestamp("2026-11-30")) == pd.Timestamp("2026-11-30")


# --- view -------------------------------------------------------------------
def test_view_truncates_and_refuses_to_peek(data):
    v = View(data, "2006-06-30")
    r = v.returns(["us_equity", CASH])
    assert r.index.max() == pd.Timestamp("2006-06-30")
    assert len(v.returns(["us_equity"], months=12)) == 12
    with pytest.raises(LookAheadError):
        v.returns(["us_equity"], end="2006-07-31")
    with pytest.raises(NotReady):
        View(data, "2003-12-31").menu()


# --- loss -------------------------------------------------------------------
def _monthly(year_returns, start="2010-01-31"):
    vals = []
    for y in year_returns:
        k = len(y) if isinstance(y, list) else 12
        vals += y if isinstance(y, list) else [(1 + y) ** (1 / 12) - 1] * 12
    return pd.Series(vals, index=pd.date_range(start, periods=len(vals), freq="ME"))


def test_calendar_check_counts_breaches_and_reports_partial_year():
    r = _monthly([-0.06, 0.10, [-0.03, -0.03, -0.03]])
    c = check(r, 0.05, CALENDAR)
    assert (c.windows, c.breaches, c.worst_at) == (2, 1, "2010")
    assert c.worst == pytest.approx(-0.06)
    assert c.in_progress[0] == "2012 to Mar" and c.in_progress[1] == pytest.approx(0.97 ** 3 - 1)


def test_missing_month_is_unverifiable_not_dropped():
    r = _monthly([0.05, -0.20, 0.05])
    r.iloc[15] = np.nan                                     # a gap in the bad year
    c = check(r, 0.05, CALENDAR)
    assert (c.windows, c.breaches, c.unverifiable) == (2, 0, 1)
    w = check(r, 0.05, ROLLING)
    assert w.unverifiable == 12 and w.windows + w.unverifiable == len(r) - 11


def test_rolling_is_stricter_than_calendar():
    # -6% from July to June, split across two calendar years of about -3% each
    vals = [0.0] * 6 + [-0.005] * 12 + [0.0] * 6
    r = pd.Series(vals, index=pd.date_range("2010-01-31", periods=24, freq="ME"))
    assert check(r, 0.05, CALENDAR).breaches == 0
    assert check(r, 0.05, ROLLING).breaches >= 1


def test_vectorised_worst_matches_check():
    rng = np.random.default_rng(3)
    idx = pd.date_range("2000-01-31", periods=60, freq="ME")
    P = rng.normal(0.005, 0.04, (4, 60))
    for d in (CALENDAR, ROLLING):
        worst = worst_many(P, idx, d)
        for i in range(4):
            assert worst[i] == pytest.approx(check(pd.Series(P[i], index=idx), .05, d).worst)


# --- walk-forward -----------------------------------------------------------
def test_fixed_mix_record_matches_hand_calculation(data):
    spec = Spec(0.10, cost_bps=10)
    m = Fixed("50/50", weights=(("us_equity", .5), ("us_bond_core", .5)))
    rec = walkforward.run(m, spec, data, "2005-01-31", "2005-12-31")
    a = data.series(("STK", "VFINX")).loc["2005"]
    b = data.series(("BND", "VBMFX")).loc["2005"]
    expect, wa, wb = [], .5, .5
    for i, (ra, rb) in enumerate(zip(a, b)):
        turnover = 0.0 if i == 0 else abs(.5 - wa) + abs(.5 - wb)
        gross = .5 * ra + .5 * rb
        expect.append(gross - 10 / 1e4 * turnover)
        wa, wb = .5 * (1 + ra) / (1 + gross), .5 * (1 + rb) / (1 + gross)
    assert np.allclose(rec.returns.to_numpy(), expect)
    assert list(rec.decisions) == [pd.Timestamp("2004-12-31")]   # annual: first + Decembers


@dataclass(frozen=True)
class _Spy(Method):
    """Records what it saw; optionally tries to peek one month ahead."""
    peek: bool = False
    schedule: str = "monthly"

    def decide(self, spec, view):
        seen = view.returns(["us_equity"]).index.max()
        assert seen <= view.as_of
        if self.peek:
            view.returns(["us_equity"], end=view.as_of + pd.offsets.MonthEnd(1))
        return Decision({"us_equity": 1.0}, {"seen": seen})


def test_methods_only_ever_see_the_past(data):
    rec = walkforward.run(_Spy("spy"), Spec(.1), data, "2005-01-31", "2006-12-31")
    assert all(d.note["seen"] == T for T, d in rec.decisions.items())
    with pytest.raises(LookAheadError):
        walkforward.run(_Spy("peeker", peek=True), Spec(.1), data, "2005-01-31", "2005-03-31")


def test_missing_data_is_an_error_not_a_zero():
    d = make_data()
    d.monthly.loc["2006-03-31", ["STK", "VFINX"]] = np.nan
    d._series.clear()
    with pytest.raises(walkforward.MissingData):
        walkforward.run(Fixed("stocks", weights=(("us_equity", 1.0),)), Spec(.1), d,
                        "2005-01-31", "2006-12-31")


def test_not_ready_when_history_too_short(data):
    with pytest.raises(NotReady):
        walkforward.run(NaiveOptimizer("opt", lookback_years=10), Spec(.1), data, "2005-01-31")


def test_same_inputs_same_record(data):
    m = NaiveOptimizer("opt", lookback_years=3, restarts=2)
    a = walkforward.run(m, Spec(.1), data, "2008-01-31").returns
    b = walkforward.run(m, Spec(.1), data, "2008-01-31").returns
    assert a.equals(b)


# --- methods ----------------------------------------------------------------
def test_stock_bills_takes_largest_share_within_limit():
    idx = pd.date_range("2000-01-31", periods=72, freq="ME")
    stock = np.full(72, 0.01)
    stock[12:24] = (1 - 0.20) ** (1 / 12) - 1                # 2001: -20%
    m = pd.DataFrame({"VFINX": stock, "^IRX": 0.0}, index=idx)
    d = Data(monthly=m, lists=[], end=idx[-1])
    dec = StockBills("sb", min_years=5).decide(Spec(.05), View(d, idx[-1]))
    s = dec.weights["us_equity"]
    # monthly rebalancing compounds the loss: (1 + s * r)^12 >= 0.95, r = 0.8^(1/12) - 1
    limit = (1 - 0.95 ** (1 / 12)) / (1 - 0.8 ** (1 / 12))
    assert s == pytest.approx(np.floor(limit * 100) / 100)
    assert worst_many(np.array([s * stock]), idx, CALENDAR)[0] >= -0.05
    assert worst_many(np.array([(s + .01) * stock]), idx, CALENDAR)[0] < -0.05


def test_inverse_vol_weights(data):
    idx = pd.date_range("2000-01-31", periods=48, freq="ME")
    rng = np.random.default_rng(1)
    z = rng.normal(0, 1, 48)
    m = pd.DataFrame({"VFINX": 0.02 * z, "VBMFX": -0.01 * z, "^IRX": 0.0}, index=idx)
    d = Data(monthly=m, lists=[], end=idx[-1])
    w = InverseVol("rp", keys=("us_equity", "us_bond_core")).decide(Spec(.1), View(d, idx[-1])).weights
    assert w["us_bond_core"] == pytest.approx(2 * w["us_equity"], rel=1e-9)


def test_optimizer_respects_the_cap_in_sample(data):
    v = View(data, "2014-12-31")
    for d in (CALENDAR, ROLLING):
        dec = NaiveOptimizer("opt", lookback_years=8).decide(Spec(.05, d), v)
        assert abs(sum(dec.weights.values()) - 1) < 1e-9
        assert dec.note["in_sample_worst"] >= -0.05 - 1e-9
        assert max(w for k, w in dec.weights.items() if k != CASH) <= 0.40 + 1e-9


# --- scoreboard -------------------------------------------------------------
def _row(name, family, cagr, breaches, windows=20):
    lc = {"breaches": breaches, "windows": windows, "breach_rate": breaches / windows}
    return {"method": name, "family": family, "cagr": cagr, "loss": {CALENDAR: lc, ROLLING: lc}}


def test_verdicts():
    rows = [_row(scoreboard.MATCHED, "baseline", .03, 1), _row("good", "candidate", .05, 1),
            _row("risky", "candidate", .07, 2), _row("slow", "baseline", .02, 0),
            _row("book", "reference", .09, 0)]
    scoreboard.verdicts(rows, Spec(.05))
    v = {r["method"]: r["verdict"] for r in rows}
    assert v[scoreboard.MATCHED] == "matched baseline"
    assert v["good"] == "eligible"
    assert "too many breaches" in v["risky"]
    assert "lower return" in v["slow"]
    assert v["book"].startswith("reference")


def test_wilson_interval_is_wide_for_short_records():
    lo, hi = scoreboard.wilson(0, 18)
    assert lo == 0 and 0.10 < hi < 0.16
    lo, hi = scoreboard.wilson(1, 36)
    assert lo < 0.01 and hi > 0.10


# --- Phase B: dynamic rules and the menu -------------------------------------
from engine import menu, rules                    # noqa: E402
from engine.methods import Dynamic                # noqa: E402


@pytest.mark.parametrize("rule,param,definition", [
    (rules.FLOOR, 5.0, CALENDAR), (rules.FLOOR, 5.0, ROLLING),
    (rules.TREND, 0.6, CALENDAR), (rules.VOL, 0.10, CALENDAR)])
def test_walkforward_rule_matches_simulate(data, rule, param, definition):
    """The month-by-month method and the vectorised simulator are the same rule."""
    spec = Spec(0.05, definition)
    rec = walkforward.run(Dynamic("d", rule=rule, param=param), spec, data, "2005-01-31")
    s = data.series(data.resolve("us_equity", data.end))
    c = data.series(CASH_CHAIN)
    start = list(s.index).index(pd.Timestamp("2005-01-31"))
    sim = rules.simulate(rule, param, s.to_numpy()[None, :], c.to_numpy()[None, :],
                         np.asarray(s.index.month), limit=.05, definition=definition,
                         cost_bps=spec.cost_bps, start=start)[0]
    assert np.allclose(rec.returns.to_numpy(), sim, atol=1e-12)


def _months(n, start_month=1):
    return (np.arange(n) + start_month - 1) % 12 + 1


def test_floor_holds_unless_one_month_falls_more_than_one_over_multiplier():
    n = 24
    S = np.zeros((1, n)); C = np.zeros((1, n))
    S[0, 12:] = -0.15                                  # every month of the year -15%
    r = rules.simulate(rules.FLOOR, 5.0, S, C, _months(n), limit=.05, definition=CALENDAR,
                       cost_bps=0)
    assert np.prod(1 + r[0]) - 1 >= -0.05
    S[0, 12:] = 0.0
    S[0, 12] = -0.25                                   # one month worse than 1/5
    r = rules.simulate(rules.FLOOR, 5.0, S, C, _months(n), limit=.05, definition=CALENDAR,
                       cost_bps=0)
    assert np.prod(1 + r[0]) - 1 < -0.05


def test_calendar_floor_resets_each_january():
    V = np.array([[1.0, 1.2, 1.1]])                    # value now 1.1, year began at 1.2
    S = np.zeros((1, 12))
    e_mid = rules.exposure(rules.FLOOR, 5.0, S, V, 1, .05, CALENDAR)[0]
    assert e_mid == pytest.approx(5 * (1.1 - .95 * 1.2) / 1.1 if 1.1 > .95 * 1.2 else 0.0)
    e_jan = rules.exposure(rules.FLOOR, 5.0, S, V, 2, .05, CALENDAR)[0]   # reset at the value now
    assert e_jan == pytest.approx(5 * .05)


def test_rolling_floor_follows_the_12_month_high():
    V = np.array([[1.0] + [1.3] + [1.0] * 11 + [1.05]])   # high 13 months ago drops out
    S = np.zeros((1, 12))
    e = rules.exposure(rules.FLOOR, 4.0, S, V, 0, .10, ROLLING)[0]
    assert e == pytest.approx(4 * (1.05 - .9 * 1.05) / 1.05)
    V[0, 5] = 1.2
    e = rules.exposure(rules.FLOOR, 4.0, S, V, 0, .10, ROLLING)[0]
    assert e == pytest.approx(max(0.0, 4 * (1.05 - .9 * 1.2) / 1.05))


def test_trend_rule_steps_out_when_below_the_average():
    up = np.full((1, 12), 0.01)
    down = np.concatenate([np.full(6, 0.01), np.full(6, -0.03)])[None, :]
    V = np.ones((1, 1))
    assert rules.exposure(rules.TREND, .7, up, V, 0, .05, CALENDAR)[0] == pytest.approx(.7)
    assert rules.exposure(rules.TREND, .7, down, V, 0, .05, CALENDAR)[0] == 0.0


def test_fit_takes_largest_setting_within_limit(data):
    s = data.series(data.resolve("us_equity", data.end))
    c = data.series(CASH_CHAIN)
    p, worst = rules.fit(rules.FIXED, s, c, limit=.05, definition=CALENDAR)
    assert worst >= -.05
    R = rules.simulate(rules.FIXED, p + .01, s.to_numpy()[None, :], c.to_numpy()[None, :],
                       np.asarray(s.index.month), limit=.05, definition=CALENDAR)
    assert worst_many(R, s.index[rules.WARMUP:], CALENDAR)[0] < -.05


def test_fitted_setting_uses_history_to_last_december_only(data):
    spec = Spec(.05)
    dec = Dynamic("d", rule=rules.FLOOR).decide(spec, View(data, "2010-06-30"))
    R = View(data, "2009-12-31").returns(["us_equity", CASH]).dropna()
    p, _ = rules.fit(rules.FLOOR, R["us_equity"], R[CASH], limit=.05, definition=CALENDAR)
    assert dec.note["setting"] == p and dec.note["fitted_to"] == "2009-12"


def test_menu_is_reproducible_and_tbills_never_breach(data):
    a = menu.build(data, limits=(.05,), definitions=(CALENDAR,))
    b = menu.build(data, limits=(.05,), definitions=(CALENDAR,))
    oa, ob = a["menus"]["5pct-cal"]["options"], b["menus"]["5pct-cal"]["options"]
    assert [o["chance"] for o in oa] == [o["chance"] for o in ob]
    low = next(o for o in oa if o["family"] == rules.FIXED and o["setting"] == .05)
    full = next(o for o in oa if o["family"] == rules.FIXED and o["setting"] == 1.0)
    assert low["chance"] <= full["chance"]
    assert "Lose at most 5%" in menu.render(a)


def test_menu_pick_takes_best_return_within_each_chance():
    mk = lambda c, t: menu.Option("x", "x", 0, c, 0, t, 0, 0, "", 0, 0)
    opts = [mk(.00, .03), mk(.009, .05), mk(.02, .045), mk(.04, .07)]
    got = [(lv, o.typical) for lv, o in menu.pick(opts, levels=(.005, .01, .03, .05))]
    assert got == [(.005, .03), (.01, .05), (.05, .07)]          # .03 level repeats .01's pick
