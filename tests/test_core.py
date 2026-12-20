"""Unit tests registered in PLAN.md ("Checks", unit tests) and tests of the parsers, on synthetic data only."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from warmetals import analysis, checks, data, guard, stats
from warmetals import events as ev
from warmetals import prices as pr


def months(start: str, n: int) -> pd.PeriodIndex:
    return pd.period_range(start, periods=n, freq="M")


# ------------------------------------------------------------------------------------------------------ prices

def test_window_price_is_value_weighted():
    idx = months("1999-01", 4)
    df = pd.DataFrame({"value_eur": [100.0, 300.0, 50.0, 0.0], "qty_kg": [10.0, 10.0, 5.0, 0.0]}, index=idx)
    p = pr.window_price(df, window=3, share=0.0, research=("1999-01", "1999-04"))
    assert np.isnan(p.iloc[0]) and np.isnan(p.iloc[1])
    assert p.iloc[2] == pytest.approx(450.0 / 25.0)
    assert p.iloc[3] == pytest.approx(350.0 / 15.0)


def test_missing_month_counts_as_zero_trade():
    idx = pd.PeriodIndex([pd.Period("2000-01", "M"), pd.Period("2000-03", "M")])
    df = pd.DataFrame({"value_eur": [10.0, 30.0], "qty_kg": [1.0, 3.0]}, index=idx)
    p = pr.window_price(df, window=3, share=0.0, research=("2000-01", "2000-03"))
    assert p[pd.Period("2000-03", "M")] == pytest.approx(10.0)


def test_floor_sets_thin_windows_missing():
    idx = months("1999-01", 12)
    q = np.array([100.0] * 12)
    q[6:9] = 1.0
    df = pd.DataFrame({"value_eur": q * 5.0, "qty_kg": q}, index=idx)
    floor = pr.floor_quantity(df, 3, 0.10, ("1999-01", "1999-12"))
    assert floor == pytest.approx(0.10 * np.median(pd.Series(q).rolling(3).sum().dropna()))
    p = pr.window_price(df, 3, 0.10, ("1999-01", "1999-12"))
    assert p[pd.Period("1999-09", "M")] != p[pd.Period("1999-09", "M")]      # 3 kg is below the floor
    assert p[pd.Period("1999-12", "M")] == pytest.approx(5.0)


def test_control_index_and_excess():
    idx = months("1999-01", 6)
    a = pd.Series([1.0, 2, 4, 8, 16, 32], index=idx)
    b = pd.Series([3.0] * 6, index=idx)
    lc = pr.control_index({"a": a, "b": b}, ("1999-01", "1999-06"))
    assert lc.iloc[:].mean() == pytest.approx(0.0)
    x = pr.excess(a, lc)
    assert np.allclose(x["e"], np.log(a) - lc)


# ------------------------------------------------------------------------------------------------------ events

def test_shock_has_no_look_ahead():
    idx = months("1990-01", 60)
    rng = np.random.default_rng(0)
    x = pd.Series(np.exp(rng.normal(size=60)), index=idx)
    s1 = ev.shock(x)
    x2 = x.copy()
    x2.iloc[40:] *= 10.0
    s2 = ev.shock(x2)
    assert np.allclose(s1.iloc[:40].dropna(), s2.iloc[:40].dropna())
    assert s1.iloc[:12].isna().all()
    assert s1.iloc[12] == pytest.approx(np.log(x.iloc[12]) - np.log(x.iloc[:12]).mean())


def test_merge_within_six_months():
    f = [pd.Period(m, "M") for m in ("2001-01", "2001-05", "2001-11", "2002-05", "2005-01")]
    assert [str(m) for m in ev.merge_flagged(f, 6)] == ["2001-01", "2005-01"]
    f = [pd.Period(m, "M") for m in ("2001-01", "2001-05", "2001-12", "2005-01")]
    assert [str(m) for m in ev.merge_flagged(f, 6)] == ["2001-01", "2001-12", "2005-01"]


def test_war_event_threshold_is_the_research_percentile():
    idx = months("1999-01", 252)
    rng = np.random.default_rng(10)
    g = pd.Series(100.0 * np.exp(rng.normal(scale=0.05, size=252)), index=idx)
    g[pd.Period("2010-06", "M")] = 1000.0
    gpr = pd.DataFrame({"GPR": g, "GPRT": g, "GPRA": g})
    events, thr, flagged = ev.war_events(gpr, ("1999-01", "2019-12"), pct=97.5)
    s = ev.shock(g).dropna()
    assert thr == pytest.approx(np.percentile(s, 97.5))
    assert pd.Period("2010-06", "M") in events
    assert abs(len(flagged) - 0.025 * len(s)) <= 2
    chk = ev.check_expected(events, ("2010-07", "2003-01"))
    assert chk["flagged"].tolist()[0] is True


def test_china_dummies_signed_and_lagged():
    idx = months("2024-01", 24)
    d = ev.china_dummies("antimony", idx)
    assert d.loc[pd.Period("2024-08", "M"), "china_l0"] == 1.0
    assert d.loc[pd.Period("2024-11", "M"), "china_l3"] == 1.0
    assert d.loc[pd.Period("2025-11", "M"), "china_l0"] == -1.0
    assert d.loc[pd.Period("2025-02", "M"), "china_l0"] == 0.0          # a tungsten event
    assert ev.china_dummies("tungsten", idx).loc[pd.Period("2025-02", "M"), "china_l0"] == 1.0


# ------------------------------------------------------------------------------------------------------- stats

def test_holm():
    adj = stats.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adj["a"] == pytest.approx(0.03) and adj["c"] == pytest.approx(0.06) and adj["b"] == pytest.approx(0.06)


def test_newey_west_zero_lags_is_white():
    rng = np.random.default_rng(1)
    X = np.c_[np.ones(200), rng.normal(size=200)]
    u = rng.normal(size=200) * (1 + np.abs(X[:, 1]))
    bread = np.linalg.inv(X.T @ X)
    white = bread @ (X * u[:, None]).T @ (X * u[:, None]) @ bread
    assert np.allclose(stats.newey_west(X, u, 0), white)


def test_stationary_bootstrap_blocks():
    rng = np.random.default_rng(2)
    i = stationary_i = stats.stationary_bootstrap(100, 6, rng, n_out=5000)
    assert i.min() >= 0 and i.max() < 100 and len(stationary_i) == 5000
    runs = np.mean(np.diff(i) % 100 == 1)
    assert 0.75 < runs < 0.9                                                # mean block of 6: 5/6 continue


def _synthetic_inputs(effect: float, seed: int, n: int = 300) -> analysis.Inputs:
    rng = np.random.default_rng(seed)
    idx = months("1999-01", n)
    shocks = pd.DataFrame({"threats": rng.normal(size=n), "acts": rng.normal(size=n)}, index=idx)
    ev_months = [idx[i] for i in (30, 80, 130, 180, 230)]
    path = analysis.planted_path(0.2, 1.0)
    e = np.cumsum(rng.normal(scale=0.02, size=n))
    e = e + effect * pd.Series(shocks["threats"].to_numpy()).shift(3).fillna(0).to_numpy()
    for m in ev_months:
        i = idx.get_loc(m)
        stop = min(n, i - 1 + len(path))
        e[i - 1:stop] += path[: stop - i + 1] * (effect > 0)
    frame = pd.DataFrame({"log_metal": e, "log_control": 0.0, "e": e}, index=idx)
    return analysis.Inputs(metals={"tungsten": frame}, shocks=shocks, war_events=ev_months)


def test_h1_detects_a_planted_response():
    inp = _synthetic_inputs(0.05, seed=3)
    res = analysis.h1(inp, ("1999-01", "2023-12"))
    row = res[res["component"] == "threats"].iloc[0]
    assert row["coef"] > 0.03 and row["p"] < 0.01


def test_permutation_p_values_with_and_without_effect():
    rng = np.random.default_rng(4)
    with_effect = analysis.h3(_synthetic_inputs(0.05, seed=5), ("1999-01", "2023-12"), rng, n_perm=2000)
    without = analysis.h3(_synthetic_inputs(0.0, seed=5), ("1999-01", "2023-12"), rng, n_perm=2000)
    assert with_effect.loc[0, "d"] < -0.1 and with_effect.loc[0, "p"] < 0.05
    assert without.loc[0, "p"] > 0.05


def test_permutation_p_is_uniform_under_the_null():
    rng = np.random.default_rng(6)
    ps = []
    for s in range(60):
        inp = _synthetic_inputs(0.0, seed=100 + s)
        ps.append(analysis.h3(inp, ("1999-01", "2023-12"), rng, n_perm=300).loc[0, "p"])
    assert 0.02 <= np.mean(np.array(ps) < 0.10) <= 0.25


def test_event_sets_respect_the_gap():
    rng = np.random.default_rng(7)
    sets = stats.draw_event_sets(np.arange(100), 5, 200, rng, gap=6)
    assert all(np.min(np.diff(np.sort(s))) > 6 for s in sets)


def test_planted_path_shape():
    p = analysis.planted_path(0.1, 0.5)
    assert p[0] == 0.0 and p[4] == pytest.approx(0.1) and p[13] == pytest.approx(0.05) and p[-1] == pytest.approx(0.05)


def test_partial_r2():
    rng = np.random.default_rng(8)
    x1, x2 = rng.normal(size=500), rng.normal(size=500)
    y = 2 * x1 + rng.normal(size=500)
    X = np.c_[np.ones(500), x1, x2]
    assert stats.partial_r2(y, X, np.array([False, True, False])) > 0.7
    assert stats.partial_r2(y, X, np.array([False, False, True])) < 0.02


def test_annual_change_needs_nine_months():
    idx = months("2000-01", 30)
    e = pd.Series(np.r_[np.zeros(12), np.ones(12), np.full(6, 5.0)], index=idx)
    ch = analysis.annual_change(e)
    assert ch[2001] == pytest.approx(1.0) and np.isnan(ch[2002])


# ------------------------------------------------------------------------------------------------------ parsers

def test_parse_comext_json_stat():
    payload = {
        "id": ["freq", "reporter", "partner", "product", "flow", "indicators", "time"],
        "size": [1, 1, 1, 1, 1, 2, 3],
        "dimension": {"indicators": {"category": {"index": {"QUANTITY_IN_100KG": 0, "VALUE_IN_EUROS": 1}}},
                      "time": {"category": {"index": {"2020-01": 0, "2020-02": 1, "2020-03": 2}}}},
        "value": {"0": 2.0, "1": 4.0, "3": 1000.0, "4": 2000.0, "5": 500.0},
    }
    df = data.parse_comext(json.dumps(payload).encode())
    assert list(df.index.astype(str)) == ["2020-01", "2020-02"]
    assert df.loc[pd.Period("2020-01", "M"), "qty_kg"] == 200.0
    assert df.loc[pd.Period("2020-02", "M"), "value_eur"] == 2000.0


MIS_2003 = """
   On the basis of preliminary data, U.S. net production of      Update
intermediate tungsten products, including metal powder and         Prices for tungsten ore concentrates, in dollars per metric ton
tungsten carbide powder produced from metal powder, in 2003      unit from Metal Bulletin, are listed below. Prices in dollars per
was 23% lower than that produced in 2002, according to the       short ton unit were converted from metric ton unit prices and
U.S. Geological Survey.                                          rounded to the nearest dollar. These prices represent combined
other tungsten materials in 2003 was slightly lower than that    for January 1-31, 2004, are as follows:
cemented carbides, mill products, catalysts, and pigments.         Low—$42/metric ton unit WO3 ($38/short ton unit WO3)
   Data for U.S. imports and exports for December 2003 will be     High—$50/metric ton unit WO3 ($45/short ton unit WO3)
                                                                  TABLE 1
"""

MIS_2016 = """
   U.S. net production of intermediate tungsten products,          Ammonium paratungstate, U.S. free market:
including metal powder and tungsten carbide powder, was              Low—$209/metric ton unit WO3 ($190/short ton unit WO3)
withheld to avoid disclosing company proprietary data.               High—$220/metric ton unit WO3 ($200/short ton unit WO3)
   The amount of tungsten contained in U.S. imports of selected    Concentrates:
materials in 2016 was 4% less than the revised quantity              Low—$187/metric ton unit WO3 ($170/short ton unit WO3)
imported during 2015 (table 2). The amount of tungsten               High—$198/metric ton unit WO3 ($180/short ton unit WO3)
  Prices for December 2016 were sourced from Platts Metals
                                                                  TABLE 1
"""


def test_parse_mis_text():
    a = data.parse_mis_text(MIS_2003)[0]
    assert a["month"] == "2004-01" and a["conc_low"] == 42.0 and a["conc_high"] == 50.0 and a["apt_low"] is None
    b = data.parse_mis_text(MIS_2016)[0]
    assert b["month"] == "2016-12" and (b["apt_low"], b["apt_high"]) == (209.0, 220.0)
    assert (b["conc_low"], b["conc_high"]) == (187.0, 198.0)


MIS_QUARTER = """
                                  TUNGSTEN IN OCTOBER, NOVEMBER, AND DECEMBER 2008
   During the quarter ending December 31, 2008, U.S. net         prices for wolframite and scheelite concentrates.
production of intermediate tungsten products, including metal
powder and tungsten carbide powder, was slightly less than net    Ammonium paratungstate, U.S. free market:
during the first three quarters of 2008 was 9% higher than net     November:
   Total U.S. reported consumption of ferrotungsten, tungsten       Low—$276/metric ton unit WO3 ($250/short ton unit WO3)
metal powder, tungsten carbide powder, tungsten scrap, and          High—$281/metric ton unit WO3 ($255/short ton unit WO3)
other tungsten materials during the quarter ending September       January:
30, 2008, was slightly higher than that consumed during the         Low—$270/metric ton unit WO3 ($245/short ton unit WO3)
quarter ending June 30, 2008. U.S. reported consumption of          High—$280/metric ton unit WO3 ($254/short ton unit WO3)
these materials during the first three quarters of 2008 was 4%    Concentrates:
higher than reported consumption during the same period in         November:
2007 (revised). The materials were used to make alloys              Low—$140/metric ton unit WO3 ($127/short ton unit WO3)
                                                                    High—$160/metric ton unit WO3 ($145/short ton unit WO3)
                                                                  TABLE 1
"""


def test_parse_mis_text_several_months():
    recs = data.parse_mis_text(MIS_QUARTER, "2008-10")
    by = {r["month"]: r for r in recs}
    assert set(by) == {"2008-11", "2009-01"}
    assert (by["2008-11"]["apt_low"], by["2008-11"]["conc_high"]) == (276.0, 160.0)
    assert by["2009-01"]["apt_high"] == 280.0 and by["2009-01"]["conc_low"] is None


def test_usgs_check_quarterly_correlation():
    idx = months("2003-01", 204)
    rng = np.random.default_rng(9)
    level = np.exp(np.cumsum(rng.normal(scale=0.05, size=204)))
    reports = pd.DataFrame({"month": [str(m) for m in idx], "report": [str(m) for m in idx],
                            "apt_low": level * 2, "apt_high": level * 2, "conc_low": level, "conc_high": level})
    res = checks.usgs_check(reports, pd.Series(level * 30, index=idx))
    assert res["pooled_quarters"] == 66 and res["pooled_corr"] == pytest.approx(1.0) and res["done"]
    assert not res["tungsten_exploratory"]


# ------------------------------------------------------------------------------------------------------- guard

def test_guard(tmp_path):
    plan = tmp_path / "PLAN.md"
    plan.write_text("# T\n\n**DRAFT of today.** Not fixed.\n")
    with pytest.raises(guard.PlanNotRegistered):
        guard.require_registered(plan)
    plan.write_text("# T\n\n**Registered on 2026-12-20**, fixed.\n")
    guard.require_registered(plan)
    guard.require_unscored("holdout", results=tmp_path)
    guard.mark_scored("holdout", results=tmp_path)
    with pytest.raises(guard.AlreadyScored):
        guard.require_unscored("holdout", results=tmp_path)
    guard.require_unscored("holdout", force=True, results=tmp_path)
    guard.require_unscored("research", results=tmp_path)


def test_h3_without_room_for_pseudo_events_is_not_testable():
    idx = months("1999-01", 60)
    rng = np.random.default_rng(11)
    e = pd.Series(np.cumsum(rng.normal(scale=0.02, size=60)), index=idx)
    frame = pd.DataFrame({"log_metal": e, "log_control": 0.0, "e": e})
    shocks = pd.DataFrame({"threats": rng.normal(size=60), "acts": rng.normal(size=60)}, index=idx)
    inp = analysis.Inputs(metals={"tungsten": frame}, shocks=shocks, war_events=[idx[i] for i in (10, 20, 30)])
    res = analysis.h3(inp, ("1999-01", "2003-12"), np.random.default_rng(0), n_perm=100)
    assert not bool(res.loc[0, "testable"]) and np.isnan(res.loc[0, "p"])


def test_h1_reports_a_series_without_enough_months():
    idx = months("1999-01", 60)
    rng = np.random.default_rng(12)
    e = pd.Series(np.cumsum(rng.normal(scale=0.02, size=60)), index=idx)
    e.iloc[10:58] = np.nan
    frame = pd.DataFrame({"log_metal": e, "log_control": 0.0, "e": e})
    shocks = pd.DataFrame({"threats": rng.normal(size=60), "acts": rng.normal(size=60)}, index=idx)
    inp = analysis.Inputs(metals={"tungsten": frame}, shocks=shocks, war_events=[])
    res = analysis.h1(inp, ("1999-01", "2003-12"))
    assert res["note"].str.startswith("not estimable").all() and res["p"].isna().all()


def test_figures_draw_on_synthetic_inputs(tmp_path):
    from warmetals import figures
    inp = _synthetic_inputs(0.05, seed=13)
    inp.metals["antimony"] = inp.metals["tungsten"].copy()
    idx = inp.metals["tungsten"].index
    share = pd.DataFrame({"china_share": np.linspace(0.9, 0.1, len(idx)), "spread_nonchina_china": 0.0}, index=idx)
    inp.extra.update({"tungsten": share, "antimony": share})
    paths = analysis.event_paths(inp, ("1999-01", "2023-12"))
    made = figures.make_all(inp, paths, tmp_path)
    assert all(p.exists() and p.stat().st_size > 10_000 for p in made)
    assert (tmp_path / "data" / "fig2_average_paths.csv").exists()
