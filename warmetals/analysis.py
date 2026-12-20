"""The registered hypotheses H1-H4, the responses and event paths reported without a threshold, and the power
simulations (PLAN.md, "Hypotheses" and "Power")."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import events as ev
from .config import (
    ALPHA,
    BLOCK_MEAN,
    H1_DELTAS,
    H1_HORIZON,
    H3_FADES,
    H3_LONG,
    H3_PREMIA,
    H3_SHORT,
    H4_MIN_MONTHS,
    H4_NW_LAGS,
    HORIZONS,
    MDE_SE,
    MERGE_MONTHS,
    METALS,
    N_BOOT,
    N_PERM,
    POWER_PERM,
    POWER_SIMS,
    RESEARCH,
    SANCTIONS,
    WAR_LAGS_H2,
)
from .stats import (
    EventContrast,
    NotEstimable,
    draw_event_sets,
    dummies_from_sets,
    holm,
    in_window,
    local_projection,
    lp_frame,
    ols,
    partial_r2,
    stationary_bootstrap,
)

COMPONENTS = ("threats", "acts")


@dataclass
class Inputs:
    """Everything the tests need: per metal a frame with log_metal, log_control and e; the standardised war shocks;
    the dated war events; SIPRI."""
    metals: dict[str, pd.DataFrame]
    shocks: pd.DataFrame
    war_events: list[pd.Period]
    sipri: pd.DataFrame | None = None
    extra: dict = field(default_factory=dict)

    def china(self, metal: str) -> pd.DataFrame:
        return ev.china_dummies(metal, self.metals[metal].index)


def metal_sample(metal: str, sample: tuple[str, str]) -> tuple[str, str]:
    """The research sample starts at the metal's first month."""
    start = max(pd.Period(sample[0], "M"), pd.Period(METALS[metal].start, "M")) if metal in METALS else \
        pd.Period(sample[0], "M")
    return (str(start), sample[1])


# ------------------------------------------------------------------------------------------------------------ H1

def h1(inp: Inputs, sample: tuple[str, str], alpha: float = ALPHA, holdout: bool = False) -> pd.DataFrame:
    rows = []
    for metal, df in inp.metals.items():
        try:
            fit = local_projection(df["e"], inp.shocks[list(COMPONENTS)], inp.china(metal), H1_HORIZON,
                                   metal_sample(metal, sample))
        except NotEstimable as err:          # a series with too few months above the floor
            for c in COMPONENTS:
                rows.append({"metal": metal, "component": c, "h": H1_HORIZON, "coef": np.nan, "se": np.nan,
                             "t": np.nan, "p": np.nan, "n": 0, "note": f"not estimable: {err}"})
            continue
        for c in COMPONENTS:
            rows.append({"metal": metal, "component": c, "h": H1_HORIZON, "coef": float(fit.coef[c]),
                         "se": float(fit.se[c]), "t": fit.t(c), "p": fit.p_greater(c), "n": fit.n, "note": ""})
    out = pd.DataFrame(rows)
    ok = out["p"].notna()
    adj = holm({i: p for i, p in out.loc[ok, "p"].items()}) if ok.any() else {}
    out["p_holm"] = [adj.get(i, np.nan) for i in out.index]
    if holdout:
        out["confirmed"] = (out["coef"] > 0) & (out["p_holm"] < alpha)
    else:
        out["supported"] = out["p_holm"] < alpha
    return out


def responses(inp: Inputs, sample: tuple[str, str], horizons=HORIZONS) -> pd.DataFrame:
    """Response paths h = 0..12 of e and of each leg to both shocks (same specification, each outcome with lags of
    its own monthly change)."""
    rows = []
    for metal, df in inp.metals.items():
        for outcome in ("e", "log_metal", "log_control"):
            for h in horizons:
                fit = local_projection(df[outcome], inp.shocks[list(COMPONENTS)], inp.china(metal), h,
                                       metal_sample(metal, sample))
                for c in COMPONENTS:
                    rows.append({"metal": metal, "outcome": outcome, "component": c, "h": h,
                                 "coef": float(fit.coef[c]), "se": float(fit.se[c]), "n": fit.n})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------------------ H3

@dataclass
class H3Setup:
    contrast: EventContrast
    months: pd.PeriodIndex
    real_pos: np.ndarray
    eligible_ord: np.ndarray
    pos_of: dict


def h3_setup(e: pd.Series, china: pd.DataFrame, war_events: list[pd.Period], sample: tuple[str, str],
             exclude: list[pd.Period] | None = None) -> H3Setup:
    empty = pd.DataFrame(index=e.index)
    y3, X3 = lp_frame(e, empty, china, H3_SHORT, sample)
    y12, X12 = lp_frame(e, empty, china, H3_LONG, sample)
    common = X3.index.intersection(X12.index)
    Z = X12.loc[common].to_numpy(float)
    con = EventContrast(y3.loc[common].to_numpy(float), y12.loc[common].to_numpy(float), Z)
    pos_of = {m.ordinal: i for i, m in enumerate(common)}
    real_pos = np.array([pos_of[m.ordinal] for m in war_events if m.ordinal in pos_of], dtype=int)
    avoid = [m.ordinal for m in (exclude if exclude is not None else war_events)]
    eligible = np.array([m.ordinal for m in common if all(abs(m.ordinal - a) > MERGE_MONTHS for a in avoid)])
    return H3Setup(con, common, real_pos, eligible, pos_of)


def h3_test(setup: H3Setup, n_perm: int, rng: np.random.Generator) -> dict:
    k = len(setup.real_pos)
    out = {"events": [str(setup.months[i]) for i in setup.real_pos], "k": k, "n": len(setup.months)}
    if k < 2:
        out.update({"testable": False, "b3": np.nan, "b12": np.nan, "d": np.nan, "p": np.nan})
        return out
    d_real = np.zeros(len(setup.months))
    d_real[setup.real_pos] = 1.0
    b3, b12 = setup.contrast.coefficients(d_real)
    try:
        sets = draw_event_sets(setup.eligible_ord, k, n_perm, rng)
    except RuntimeError:            # too few months away from the events to place a pseudo-event set
        out.update({"testable": False, "b3": b3, "b12": b12, "d": b12 - b3, "p": np.nan})
        return out
    pos = np.vectorize(setup.pos_of.get)(sets)
    d_perm = setup.contrast.contrast(dummies_from_sets(len(setup.months), pos))
    d = b12 - b3
    out.update({"testable": True, "b3": b3, "b12": b12, "d": d, "p": float(np.mean(d_perm <= d))})
    return out


def h3(inp: Inputs, sample: tuple[str, str], rng: np.random.Generator, n_perm: int = N_PERM,
       alpha: float = ALPHA, holdout: bool = False) -> pd.DataFrame:
    rows = []
    for metal, df in inp.metals.items():
        setup = h3_setup(df["e"], inp.china(metal), inp.war_events, metal_sample(metal, sample))
        r = h3_test(setup, n_perm, rng)
        r["metal"] = metal
        r["events"] = " ".join(r["events"])
        rows.append(r)
    out = pd.DataFrame(rows)
    ok = out["testable"]
    adj = holm({i: p for i, p in out.loc[ok, "p"].items()}) if ok.any() else {}
    out["p_holm"] = [adj.get(i, np.nan) for i in out.index]
    if holdout:
        out["confirmed"] = ok & (out["d"] < 0) & (out["p_holm"] < alpha)
    else:
        out["supported"] = ok & (out["p_holm"] < alpha)
    return out[["metal", "k", "events", "n", "testable", "b3", "b12", "d", "p", "p_holm"] +
               (["confirmed"] if holdout else ["supported"])]


# ------------------------------------------------------------------------------------------------------------ H2

def h2_frame(e: pd.Series, shocks: pd.DataFrame, china: pd.DataFrame, start: str, end: str):
    idx = e.index
    X = pd.DataFrame({"const": 1.0}, index=idx).join(china.reindex(idx).fillna(0.0))
    for c in COMPONENTS:
        s = shocks[c].reindex(idx)
        for k in range(WAR_LAGS_H2 + 1):
            X[f"{c}_l{k}"] = s.shift(k)
    y = e.diff()
    keep = in_window(idx, start, end) & y.notna().to_numpy() & X.notna().all(axis=1).to_numpy()
    china_block = np.array([c.startswith("china") for c in X.columns])
    war_block = np.array([c.startswith(COMPONENTS) for c in X.columns])
    return y[keep].to_numpy(float), X[keep].to_numpy(float), china_block, war_block, int(keep.sum())


def h2(inp: Inputs, start: str, end: str, rng: np.random.Generator, n_boot: int = N_BOOT,
       alpha: float = ALPHA) -> pd.DataFrame:
    rows = []
    for metal, df in inp.metals.items():
        y, X, cb, wb, n = h2_frame(df["e"], inp.shocks, inp.china(metal), start, end)
        pc, pw = partial_r2(y, X, cb), partial_r2(y, X, wb)
        diffs = np.empty(n_boot)
        for b in range(n_boot):
            i = stationary_bootstrap(n, BLOCK_MEAN, rng)
            diffs[b] = partial_r2(y[i], X[i], cb) - partial_r2(y[i], X[i], wb)
        rows.append({"metal": metal, "start": start, "end": end, "n": n, "partial_r2_china": pc,
                     "partial_r2_war": pw, "diff": pc - pw, "p": float(np.mean(diffs <= 0)),
                     "china_events_in_span": int((X[:, cb][:, 0] != 0).sum())})
    out = pd.DataFrame(rows)
    adj = holm(dict(enumerate(out["p"])))
    out["p_holm"] = [adj[i] for i in range(len(out))]
    out["supported"] = out["p_holm"] < alpha
    return out


# ------------------------------------------------------------------------------------------------------------ H4

def annual_change(e: pd.Series, min_months: int = H4_MIN_MONTHS) -> pd.Series:
    g = e.dropna().groupby(e.dropna().index.year)
    means = g.mean().where(g.count() >= min_months)
    return means.diff()


def h4(inp: Inputs, last_outcome_year: int, growth_col: str = "world_growth", alpha: float = ALPHA) -> pd.DataFrame:
    rows = []
    for metal, df in inp.metals.items():
        dy = annual_change(df["e"])
        x = inp.sipri[growth_col]
        frame = pd.DataFrame({"y": dy.shift(-1), "x": x}).dropna()   # x of year y with the change in year y+1
        frame = frame[(frame.index >= 1999) & (frame.index + 1 <= last_outcome_year)]
        X = pd.DataFrame({"const": 1.0, "x": frame["x"]}, index=frame.index)
        fit = ols(frame["y"], X, nw_lags=H4_NW_LAGS)
        rows.append({"metal": metal, "growth": growth_col, "years": f"{frame.index.min()}-{frame.index.max()}",
                     "n": fit.n, "slope": float(fit.coef["x"]), "se": float(fit.se["x"]),
                     "p": fit.p_greater("x"), "mde": MDE_SE * float(fit.se["x"])})
    out = pd.DataFrame(rows)
    adj = holm(dict(enumerate(out["p"])))
    out["p_holm"] = [adj[i] for i in range(len(out))]
    out["supported"] = out["p_holm"] < alpha
    return out


# --------------------------------------------------------------------------------------------- event paths

def event_paths(inp: Inputs, sample: tuple[str, str], months_before: int = 3, months_after: int = 12) -> pd.DataFrame:
    """x(t+k) - x(t-1) for k = -3..12 around each war event, each of the metal's China events and each sanctions
    date in the sample, for e, both legs, China's share of EU imports and the non-China / China price spread."""
    rows = []
    for metal, df in inp.metals.items():
        evs = [("war", m, 1) for m in inp.war_events] + [("china", m, s) for m, s in ev.china_events(metal)] + \
            [("sanctions", pd.Period(m, "M"), 1) for m, _ in SANCTIONS]
        extra = inp.extra.get(metal)
        series = {c: df[c] for c in ("e", "log_metal", "log_control")}
        if isinstance(extra, pd.DataFrame):
            series.update({c: extra[c] for c in extra.columns})
        for kind, m, sign in evs:
            if not in_window(pd.PeriodIndex([m]), *metal_sample(metal, sample))[0]:
                continue
            for col, x in series.items():
                base = x.get(m - 1, np.nan)
                rec = {"metal": metal, "kind": kind, "event": str(m), "sign": sign, "series": col}
                for k in range(-months_before, months_after + 1):
                    rec[str(k)] = float(x.get(m + k, np.nan) - base)
                rows.append(rec)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------------- power

def power_h1(inp: Inputs, rng: np.random.Generator, n_sims: int = POWER_SIMS, deltas=H1_DELTAS,
             sample: tuple[str, str] = RESEARCH) -> pd.DataFrame:
    """Null series from resampled monthly changes of e (stationary blocks, mean 6), cumulated; delta x (standardised
    shock) added to the 3-month change for both components; the four tests run as registered."""
    out = []
    for delta in deltas:
        rej = {(m, c): 0 for m in inp.metals for c in COMPONENTS}
        rej_holm = dict(rej)
        for _ in range(n_sims):
            ps = {}
            for metal, df in inp.metals.items():
                win = metal_sample(metal, sample)
                e = df["e"][in_window(df.index, *win)]
                de = e.diff().dropna().to_numpy()
                i = stationary_bootstrap(len(de), BLOCK_MEAN, rng, n_out=len(e) - 1)
                e0 = float(e.dropna().iloc[0])
                e_null = pd.Series(e0 + np.concatenate([[0.0], np.cumsum(de[i])]), index=e.index)
                y, X = lp_frame(e_null, inp.shocks[list(COMPONENTS)], inp.china(metal), H1_HORIZON, win)
                y = y + delta * (X["threats"] + X["acts"])
                fit = ols(y, X, nw_lags=H1_HORIZON + 1)
                for c in COMPONENTS:
                    ps[(metal, c)] = fit.p_greater(c)
            adj = holm(ps)
            for key, p in ps.items():
                rej[key] += p < ALPHA
                rej_holm[key] += adj[key] < ALPHA
        for (metal, c), r in rej.items():
            out.append({"delta": delta, "metal": metal, "component": c, "power": r / n_sims,
                        "power_holm": rej_holm[(metal, c)] / n_sims, "sims": n_sims})
    return pd.DataFrame(out)


def planted_path(premium: float, fade: float, h_max: int = 60) -> np.ndarray:
    """Added to e at months t-1 .. t+h_max: 0 at t-1, straight to the premium at t+3, straight to (1-fade) x premium
    at t+12, held afterwards."""
    h = np.arange(-1, h_max + 1)
    up = premium * (h + 1) / (H3_SHORT + 1)
    down = premium * (1 - fade * (h - H3_SHORT) / (H3_LONG - H3_SHORT))
    return np.where(h <= H3_SHORT, up, np.where(h <= H3_LONG, down, premium * (1 - fade)))


def power_h3(inp: Inputs, rng: np.random.Generator, n_sims: int = POWER_SIMS, premia=H3_PREMIA, fades=H3_FADES,
             n_perm: int = POWER_PERM, sample: tuple[str, str] = RESEARCH) -> pd.DataFrame:
    out = []
    base = {}
    for metal, df in inp.metals.items():
        win = metal_sample(metal, sample)
        setup = h3_setup(df["e"], inp.china(metal), inp.war_events, win)
        base[metal] = (win, len(setup.real_pos), setup.eligible_ord)
    for premium in premia:
        for fade in fades:
            rej = {m: 0 for m in inp.metals}
            rej_holm = dict(rej)
            for _ in range(n_sims):
                ps = {}
                for metal, df in inp.metals.items():
                    win, k, eligible = base[metal]
                    k = max(k, 2)
                    planted = draw_event_sets(eligible, k, 1, rng)[0]
                    e = df["e"].copy()
                    path = planted_path(premium, fade)
                    arr = e.to_numpy(copy=True)
                    ords = np.array([m.ordinal for m in e.index])
                    for o in planted:
                        start = int(np.searchsorted(ords, o - 1))
                        stop = min(len(arr), start + len(path))
                        arr[start:stop] += path[: stop - start]
                        arr[stop:] += path[-1]
                    e_planted = pd.Series(arr, index=e.index)
                    months = [pd.Period(ordinal=int(o), freq="M") for o in planted]
                    setup = h3_setup(e_planted, inp.china(metal), months, win)
                    ps[metal] = h3_test(setup, n_perm, rng)["p"]
                adj = holm(ps)
                for metal, p in ps.items():
                    rej[metal] += p < ALPHA
                    rej_holm[metal] += adj[metal] < ALPHA
            for metal in inp.metals:
                out.append({"premium": premium, "fade": fade, "metal": metal, "events": max(base[metal][1], 2),
                            "power": rej[metal] / n_sims, "power_holm": rej_holm[metal] / n_sims, "sims": n_sims,
                            "perm_draws": n_perm})
    return pd.DataFrame(out)
