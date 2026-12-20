"""The registered checks (PLAN.md, "Checks"): Comext against USGS and Fastmarkets, the homogeneity of the codes, the
war-event rule against UCDP, and the China event list against the OECD Inventory."""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import data
from . import prices as pr
from .config import (
    APT_WO3,
    CN8,
    FASTMARKETS_POINTS,
    METALS,
    PARTNER_ALL,
    USGS_CHECK,
    USGS_MIN_CORR,
    USGS_MIN_QUARTERS,
)


def usgs_monthly(reports: pd.DataFrame) -> pd.DataFrame:
    """Midpoints of the quoted ranges by the month the prices refer to (a later report wins)."""
    r = reports.dropna(subset=["month"]).copy()
    r["apt"] = (r["apt_low"] + r["apt_high"]) / 2
    r["concentrate"] = (r["conc_low"] + r["conc_high"]) / 2
    r = r.sort_values("report").drop_duplicates("month", keep="last")
    out = r.set_index(pd.PeriodIndex(r["month"], freq="M"))[["apt", "concentrate"]].astype(float)
    return out.sort_index()


def quarterly_changes(s: pd.Series) -> pd.Series:
    q = s[s.index.month.isin([3, 6, 9, 12])].dropna()
    lq = np.log(q)
    ords = np.array([p.ordinal for p in lq.index])
    consecutive = np.r_[False, np.diff(ords) == 3]
    return lq.diff()[consecutive]


def usgs_check(reports: pd.DataFrame, comext_price: pd.Series) -> dict:
    m = usgs_monthly(reports)
    pieces, segs = [], {}
    for col, (start, end) in USGS_CHECK.items():
        win = (m.index >= pd.Period(start, "M")) & (m.index <= pd.Period(end, "M"))
        u = quarterly_changes(m.loc[win, col])
        c = quarterly_changes(comext_price[(comext_price.index >= pd.Period(start, "M")) &
                                           (comext_price.index <= pd.Period(end, "M"))])
        both = pd.concat({"usgs": u, "comext": c}, axis=1).dropna()
        segs[col] = {"quarters": len(both), "corr": float(both.corr().iloc[0, 1]) if len(both) > 2 else None,
                     "months_parsed": int(m.loc[win, col].notna().sum())}
        pieces.append(both)
    pooled = pd.concat(pieces)
    n = len(pooled)
    corr = float(pooled.corr().iloc[0, 1]) if n > 2 else None
    done = n >= USGS_MIN_QUARTERS
    return {"segments": segs, "pooled_quarters": n, "pooled_corr": corr, "done": done,
            "tungsten_exploratory": bool(done and corr is not None and corr < USGS_MIN_CORR),
            "reports_read": int(len(reports)), "reports_with_month": int(reports["month"].notna().sum()),
            "rule": f"pooled correlation of quarterly log changes; exploratory below {USGS_MIN_CORR}, "
                    f"not done below {USGS_MIN_QUARTERS} quarters"}


def fastmarkets_check(tungsten: pd.DataFrame, eurusd: pd.Series) -> pd.DataFrame:
    """Fastmarkets APT cif Rotterdam (public points) in EUR per kg of APT beside the Comext unit value of the same
    month and the three-month price ending in it."""
    uv = pr.unit_value(tungsten)
    p3 = pr.window_price(tungsten)
    rows = []
    for day, low, high in FASTMARKETS_POINTS:
        month = pd.Period(day[:7], "M")
        mid = high if low is None else (low + high) / 2
        fx = eurusd.get(month, np.nan)
        fm = mid * APT_WO3 / 10.0 / fx if not pd.isna(fx) else np.nan
        rows.append({"date": day, "fastmarkets_usd_mtu": mid, "basis": "top of range" if low is None else "mid",
                     "usd_per_eur": fx, "fastmarkets_eur_kg_apt": fm,
                     "comext_unit_value_eur_kg": uv.get(month, np.nan),
                     "comext_3m_price_eur_kg": p3.get(month, np.nan)})
    out = pd.DataFrame(rows)
    out["comext_3m_over_fastmarkets"] = out["comext_3m_price_eur_kg"] / out["fastmarkets_eur_kg_apt"]
    return out


def homogeneity_check() -> pd.DataFrame:
    """If the CN8 code under each HS6 code equals it month by month, Comext offers no finer code."""
    rows = []
    for metal, cn8 in CN8.items():
        hs6 = data.load_comext(METALS[metal].code, PARTNER_ALL)
        try:
            fine = data.load_comext(cn8, PARTNER_ALL)
        except Exception as e:  # noqa: BLE001 - reported, not fatal
            rows.append({"metal": metal, "cn8": cn8, "months": 0, "max_rel_diff_value": np.nan, "note": str(e)[:80]})
            continue
        j = hs6.join(fine, rsuffix="_cn8", how="inner")
        rel = (j["value_eur"] - j["value_eur_cn8"]).abs() / j["value_eur"]
        single = cn8.endswith("00")
        rows.append({"metal": metal, "cn8": cn8, "months": len(j), "months_hs6": len(hs6),
                     "months_differing": int((rel > 1e-9).sum()), "max_rel_diff_value": float(rel.max()),
                     "note": ("the HS6 code has a single CN8 line (ending in 00), so Comext offers no finer code"
                              if single else "the HS6 code is split into several CN8 lines")})
    return pd.DataFrame(rows)


def ucdp_check(ucdp: pd.DataFrame, war_events: list[pd.Period], first_year: int = 1999,
               tolerance: int = 2) -> pd.DataFrame:
    """Interstate conflict episodes (UCDP/PRIO type 2) that start from `first_year`, and whether a war event falls
    within `tolerance` months of the start."""
    u = ucdp[(ucdp["type_of_conflict"] == 2)].copy()
    u["start"] = pd.to_datetime(u["start_date2"], errors="coerce")
    u = u[u["start"].dt.year >= first_year].drop_duplicates(["conflict_id", "start_date2"])
    rows = []
    for _, r in u.sort_values("start").iterrows():
        m = pd.Period(r["start"], "M")
        near = [e for e in war_events if abs((e - m).n) <= tolerance]
        rows.append({"conflict_id": r["conflict_id"], "sides": f"{r['side_a']} - {r['side_b']}",
                     "episode_start": str(r["start"].date()), "war_event_within_2m": bool(near),
                     "event": str(near[0]) if near else ""})
    return pd.DataFrame(rows)


def oecd_check(codes: dict[str, str]) -> pd.DataFrame:
    """Years in which the OECD Inventory records each type of measure by China, by HS6 code. A measure counts as
    in force in a year with a value other than 0, 'no' or 'nd' or with a description of its amount."""
    rows = []
    for label, code in codes.items():
        d = data.load_oecd(code)
        for ptype, g in d.groupby("POLICY_TYPE"):
            vals = g[g["POLICY_DESCRIPTION"].isin(["VAL", "ADD"])]
            live = vals[~vals["OBS_VALUE"].astype(str).str.strip().isin(["0", "no", "nd", "0.0", "nan"])]
            years = sorted(set(live["TIME_PERIOD"].astype(int)))
            if not years:
                continue
            rates = sorted(set(g[g["POLICY_DESCRIPTION"] == "VAL"]["OBS_VALUE"].astype(str)))
            rows.append({"product": label, "hs6": code, "measure": ptype, "first_year": years[0],
                         "last_year": years[-1], "years": len(years), "values": ", ".join(rates)[:60]})
    names = {"M1": "export tax", "M2": "export surtax", "M3": "export quota", "M4": "export prohibition",
             "M5": "fiscal tax on exports", "M6": "licensing requirement"}
    out = pd.DataFrame(rows)
    if len(out):
        out["measure"] = out["measure"].map(lambda x: names.get(x, x))
    return out
