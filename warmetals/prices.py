"""Prices from customs values (PLAN.md, "Metals and prices"): value-weighted unit values over a window of months,
a quantity floor fixed on the research sample, the control index and the excess price."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import FLOOR_SHARE, RESEARCH, WINDOW


def regular(df: pd.DataFrame, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    """Every month from the first record (or start) to the last (or end); a month without a record had no imports
    recorded, so its value and quantity are zero."""
    first = df.index.min() if start is None else pd.Period(start, "M")
    last = df.index.max() if end is None else pd.Period(end, "M")
    return df.reindex(pd.period_range(first, last, freq="M")).fillna(0.0)


def window_sums(df: pd.DataFrame, window: int = WINDOW) -> pd.DataFrame:
    reg = regular(df)
    return reg.rolling(window, min_periods=window).sum()


def floor_quantity(df: pd.DataFrame, window: int = WINDOW, share: float = FLOOR_SHARE,
                   research: tuple[str, str] = RESEARCH) -> float:
    """share x the median window quantity over the research months."""
    q = window_sums(df, window)["qty_kg"]
    q = q[(q.index >= pd.Period(research[0], "M")) & (q.index <= pd.Period(research[1], "M"))].dropna()
    return float(share * q.median())


def window_price(df: pd.DataFrame, window: int = WINDOW, share: float = FLOOR_SHARE,
                 research: tuple[str, str] = RESEARCH) -> pd.Series:
    """P_t = sum of values / sum of quantities over the last `window` months (EUR/kg); missing below the floor."""
    s = window_sums(df, window)
    floor = floor_quantity(df, window, share, research)
    p = s["value_eur"] / s["qty_kg"]
    return p.where(s["qty_kg"] >= floor).where(s["qty_kg"] > 0)


def control_index(prices: dict[str, pd.Series], research: tuple[str, str] = RESEARCH) -> pd.Series:
    """log index_C = equal-weight mean of each control's log price, each minus its research-sample mean."""
    legs = []
    for p in prices.values():
        lp = np.log(p)
        mean = lp[(lp.index >= pd.Period(research[0], "M")) & (lp.index <= pd.Period(research[1], "M"))].mean()
        legs.append(lp - mean)
    return pd.concat(legs, axis=1).mean(axis=1, skipna=False).rename("log_control")


def excess(metal_price: pd.Series, log_control: pd.Series) -> pd.DataFrame:
    """e = log P_M - log index_C, with both legs."""
    out = pd.concat({"log_metal": np.log(metal_price), "log_control": log_control}, axis=1)
    out["e"] = out["log_metal"] - out["log_control"]
    return out


def china_share(all_partners: pd.DataFrame, china: pd.DataFrame, window: int = WINDOW) -> pd.Series:
    a = window_sums(all_partners, window)["qty_kg"]
    c = window_sums(china, window)["qty_kg"].reindex(a.index).fillna(0.0)
    return (c / a).where(a > 0).rename("china_share")


def non_china_spread(all_partners: pd.DataFrame, china: pd.DataFrame, window: int = WINDOW) -> pd.Series:
    """log price of imports from outside China minus log price of imports from China (window sums)."""
    a = window_sums(all_partners, window)
    c = window_sums(china, window).reindex(a.index).fillna(0.0)
    rest_q = a["qty_kg"] - c["qty_kg"]
    rest = (a["value_eur"] - c["value_eur"]) / rest_q
    cn = c["value_eur"] / c["qty_kg"]
    ok = (rest_q > 0) & (c["qty_kg"] > 0) & (rest > 0)
    return (np.log(rest.where(ok)) - np.log(cn.where(ok))).rename("spread")


def unit_value(df: pd.DataFrame) -> pd.Series:
    return (df["value_eur"] / df["qty_kg"]).where(df["qty_kg"] > 0)
