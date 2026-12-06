import itertools

import numpy as np
import pandas as pd
import pytest

from universe import stats


def _brute_nnls(a, b):
    """Best non-negative least-squares fit by trying every active set."""
    n = a.shape[1]
    best_rss, best_x = np.inf, None
    for k in range(n + 1):
        for subset in itertools.combinations(range(n), k):
            x = np.zeros(n)
            if subset:
                xs = np.linalg.lstsq(a[:, subset], b, rcond=None)[0]
                if (xs < -1e-12).any():
                    continue
                x[list(subset)] = xs
            rss = float(np.sum((a @ x - b) ** 2))
            if rss < best_rss - 1e-12:
                best_rss, best_x = rss, x
    return best_x


def test_nnls_matches_brute_force():
    rng = np.random.default_rng(0)
    for _ in range(300):
        m, n = int(rng.integers(5, 30)), int(rng.integers(1, 6))
        a, b = rng.normal(size=(m, n)), rng.normal(size=m)
        x = stats.nnls(a, b)
        assert (x >= 0).all()
        rss = np.sum((a @ x - b) ** 2)
        assert rss == pytest.approx(np.sum((a @ _brute_nnls(a, b) - b) ** 2), rel=1e-9, abs=1e-12)


def _factors(seed, weeks=156):
    rng = np.random.default_rng(seed)
    return rng, rng.normal(0, .02, weeks), rng.normal(0, .01, weeks), rng.normal(0, .03, weeks)


def test_near_copies_need_same_direction_and_same_scale():
    rng, a, b, c = _factors(1)
    weeks = len(a)
    cols = [a + rng.normal(0, .001, weeks) for _ in range(3)]      # 0-2 clones of a
    cols.append(2 * a + rng.normal(0, .002, weeks))                 # 3: a at twice the vol
    cols += [b + rng.normal(0, .0005, weeks) for _ in range(2)]     # 4-5 clones of b
    cols.append(c)                                                  # 6 unrelated
    d = stats.copy_distance(np.column_stack(cols), min_corr=.97, max_vol_ratio=1.25)
    assert stats.near_copy_clusters(d) == [[0, 1, 2], [3], [4, 5], [6]]


def test_complete_linkage_does_not_chain():
    # 0~1 and 1~2 but 0 and 2 are too far apart: never one cluster of three.
    d = np.array([[0, .9, 1.5], [.9, 0, .9], [1.5, .9, 0]])
    clusters = stats.near_copy_clusters(d)
    assert len(clusters) == 2 and [0, 1, 2] not in clusters


def _kept(decisions):
    return sorted(i for i, d in decisions.items() if d.kept)


def test_drops_mixtures_but_not_what_long_only_cannot_build():
    rng, a, b, c = _factors(2)
    weeks = len(a)
    balanced = .6 * a + .4 * b + rng.normal(0, .0005, weeks)   # a mix of kept funds
    inverse = -a + rng.normal(0, .001, weeks)                  # needs a short position
    r = np.column_stack([a, b, balanced, c, inverse])
    decisions = stats.select_distinct(r, [[0, 1, 2, 3, 4]], max_r2=.95, min_resid_vol=.02)
    assert _kept(decisions) == [0, 1, 3, 4]
    mix = decisions[2]
    assert mix.r2 > .99
    assert dict(mix.explained_by) == pytest.approx({0: .6, 1: .4}, abs=.02)


def test_scaled_down_copy_is_reproducible_scaled_up_only_with_borrowing():
    rng, a, _, _ = _factors(3)
    weeks = len(a)
    shorter = .6 * a + rng.normal(0, .0005, weeks)     # e.g. IEI vs IEF
    longer = 1.6 * a + rng.normal(0, .001, weeks)      # e.g. TLT vs a core bond fund
    r = np.column_stack([a, shorter, longer])
    unlevered = stats.select_distinct(r, [[0, 1, 2]], max_r2=.95, min_resid_vol=.02)
    # `shorter` is 0.6 x `a` + cash; `longer` can't be built from `a` without borrowing.
    assert _kept(unlevered) == [0, 2]
    levered = stats.select_distinct(r, [[0, 1, 2]], max_r2=.95, min_resid_vol=.02,
                                    max_total_weight=None)
    assert _kept(levered) == [0]


def test_stages_are_nested_and_fixed_cash_is_not_a_regressor():
    rng, a, b, c = _factors(5)
    weeks = len(a)
    cash = 1e-4 + rng.normal(0, 1e-6, weeks)
    near_cash = 1e-4 + rng.normal(0, 2e-4, weeks)       # 0.14%/yr vol: cash-like
    r = np.column_stack([cash, a, b, c, .5 * a + .5 * c, near_cash])
    d = stats.select_distinct(r, [[1, 2], [3, 4, 5]], fixed=(0,), max_r2=.95,
                              min_resid_vol=.01)
    assert _kept(d) == [0, 1, 2, 3]
    assert d[1].stage == 1 and d[3].stage == 2
    assert d[5].kept is False and d[5].resid_vol < .01
    assert all(j != 0 for i in d for j, _ in d[i].explained_by)


def test_regressor_cap_stops_overfitting_with_many_kept_funds():
    rng = np.random.default_rng(6)
    r = rng.normal(0, .02, (156, 151))          # 150 unrelated funds + 1 more unrelated
    capped = stats.select_distinct(r, [list(range(151))], max_r2=.9, min_resid_vol=.01)
    assert all(d.kept for d in capped.values())
    assert capped[150].r2 < .2
    # Without the cap, 150 regressors on 156 weeks "explain" pure noise.
    uncapped = stats.span_fit(r[:, 150], r[:, :150], max_total_weight=None)
    assert uncapped.r2 > .4


def test_weekly_returns_only_keeps_funds_with_the_whole_window():
    idx = pd.bdate_range("2020-01-01", "2023-12-29")
    px = pd.DataFrame({"OLD": np.linspace(100, 130, len(idx)), "NEW": np.nan}, index=idx)
    px.loc["2021-06-01":, "NEW"] = 50.0
    r = stats.weekly_returns(px, pd.Timestamp("2021-01-01"), pd.Timestamp("2023-12-29"))
    assert list(r.columns) == ["OLD"]
    assert r.index.min() > pd.Timestamp("2021-01-01")
    assert r.index.max() == pd.Timestamp("2023-12-29")
    total = (1 + r["OLD"]).prod() - 1
    start_px = px.loc[:"2021-01-01", "OLD"].iloc[-1]
    assert total == pytest.approx(130 / start_px - 1, rel=1e-9)
