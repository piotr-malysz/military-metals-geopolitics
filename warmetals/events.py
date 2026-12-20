"""War shocks and events, China supply events and rearmament (PLAN.md, "Events")."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    CHINA_EVENTS,
    CHINA_LAGS,
    MERGE_MONTHS,
    RESEARCH,
    SD_WINDOW,
    SHOCK_LOOKBACK,
    WAR_PERCENTILE,
)


def _in(idx: pd.PeriodIndex, window: tuple[str, str]) -> np.ndarray:
    return np.asarray((idx >= pd.Period(window[0], "M")) & (idx <= pd.Period(window[1], "M")))


def shock(x: pd.Series, lookback: int = SHOCK_LOOKBACK) -> pd.Series:
    """s_t = log x_t - mean(log x_{t-lookback} .. log x_{t-1}); uses no month after t."""
    lx = np.log(x.astype(float))
    return (lx - lx.shift(1).rolling(lookback, min_periods=lookback).mean()).rename(x.name)


def standardise(s: pd.Series, window: tuple[str, str] = SD_WINDOW) -> pd.Series:
    return s / s[_in(s.index, window)].std(ddof=1)


def war_shocks(gpr: pd.DataFrame) -> pd.DataFrame:
    """Standardised shocks to threats (GPRT) and acts (GPRA)."""
    return pd.DataFrame({"threats": standardise(shock(gpr["GPRT"])), "acts": standardise(shock(gpr["GPRA"]))})


def war_events(gpr: pd.DataFrame, research: tuple[str, str] = RESEARCH, pct: float = WAR_PERCENTILE,
               merge: int = MERGE_MONTHS) -> tuple[list[pd.Period], float, list[pd.Period]]:
    """Months whose shock to the total index is at or above the research-sample percentile; months within `merge`
    months of the previous flagged month join its event, which is dated by its first month. Returns the events,
    the threshold and every flagged month."""
    s = shock(gpr["GPR"]).dropna()
    thr = float(np.percentile(s[_in(s.index, research)], pct))
    flagged = list(s.index[s >= thr])
    return merge_flagged(flagged, merge), thr, flagged


def merge_flagged(flagged: list[pd.Period], merge: int = MERGE_MONTHS) -> list[pd.Period]:
    """A flagged month within `merge` months of the previous flagged month joins its event."""
    events, last = [], None
    for m in sorted(flagged):
        if last is None or (m - last).n > merge:
            events.append(m)
        last = m
    return events


def check_expected(events: list[pd.Period], expected: tuple[str, ...], tolerance: int = 1) -> pd.DataFrame:
    """Whether each expected episode is flagged within `tolerance` months (reported; the rule is not tuned)."""
    rows = []
    for e in expected:
        p = pd.Period(e, "M")
        near = [m for m in events if abs((m - p).n) <= tolerance]
        rows.append({"expected": e, "flagged": bool(near), "event": str(near[0]) if near else ""})
    return pd.DataFrame(rows)


def china_events(metal: str) -> list[tuple[pd.Period, int]]:
    return [(pd.Period(e.month, "M"), e.sign) for e in CHINA_EVENTS if e.metal in (metal, "both")]


def china_dummies(metal: str, index: pd.PeriodIndex, lags: int = CHINA_LAGS) -> pd.DataFrame:
    """Signed dummies for the metal's China events at months t, t-1, .., t-(lags-1)."""
    base = pd.Series(0.0, index=index)
    for month, sign in china_events(metal):
        if month in base.index:
            base[month] = float(sign)
    return pd.DataFrame({f"china_l{k}": base.shift(k).fillna(0.0) for k in range(lags)})


def event_dummy(months: list[pd.Period], index: pd.PeriodIndex) -> pd.Series:
    d = pd.Series(0.0, index=index, name="event")
    for m in months:
        if m in d.index:
            d[m] = 1.0
    return d
