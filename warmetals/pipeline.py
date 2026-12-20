"""Builds the inputs of the tests from the downloaded data, for the primary specification and each registered
sensitivity (PLAN.md, "Checks")."""

from __future__ import annotations

import functools
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import data
from . import events as ev
from . import prices as pr
from .analysis import Inputs
from .config import CONTROLS, FLOOR_SHARE, METALS, PANDEMIC, PARTNER_ALL, PARTNER_CN, WINDOW


@dataclass(frozen=True)
class Variant:
    name: str = "primary"
    codes: tuple[tuple[str, str], ...] = ()      # (metal, HS6 code) overrides
    partner: str = PARTNER_ALL                   # partner of the metal price (China-only: CN)
    window: int = WINDOW
    floor: float = FLOOR_SHARE
    controls: str = "comext"                     # or "worldbank"
    index: str = "gpr"                           # or "ai_gpr"
    drop: tuple[str, str] | None = None          # months set to missing
    only: tuple[str, ...] = field(default=())    # metals to keep (default all)


SENSITIVITIES = (
    Variant("controls_worldbank", controls="worldbank"),
    Variant("floor_5pct", floor=0.05),
    Variant("floor_20pct", floor=0.20),
    Variant("window_1m", window=1),
    Variant("window_6m", window=6),
    Variant("tungsten_ores_261100", codes=(("tungsten", "261100"),), only=("tungsten",)),
    Variant("tungsten_unwrought_810194", codes=(("tungsten", "810194"),), only=("tungsten",)),
    Variant("antimony_oxides_282580", codes=(("antimony", "282580"),), only=("antimony",)),
    Variant("china_only", partner=PARTNER_CN),
    Variant("ai_gpr", index="ai_gpr"),
    Variant("no_pandemic", drop=PANDEMIC),
)


@functools.lru_cache(maxsize=None)
def comext(code: str, partner: str) -> pd.DataFrame:
    return data.load_comext(code, partner)


@functools.lru_cache(maxsize=None)
def index_data(which: str) -> pd.DataFrame:
    return data.load_gpr() if which == "gpr" else data.load_ai_gpr()


@functools.lru_cache(maxsize=1)
def sipri() -> pd.DataFrame:
    return data.load_sipri()


def control_log_index(v: Variant) -> pd.Series:
    if v.controls == "comext":
        prices = {k: pr.window_price(comext(code, PARTNER_ALL), v.window, v.floor) for k, code in CONTROLS.items()}
    else:
        wb = data.load_worldbank()
        fx = data.load_eurusd()
        prices = {k: (wb[k] / fx.reindex(wb.index) / 1000.0).dropna() for k in CONTROLS}
    return pr.control_index(prices)


def build(v: Variant = Variant()) -> Inputs:
    codes = dict(v.codes)
    log_c = control_log_index(v)
    metals, extra = {}, {}
    for metal, spec in METALS.items():
        if v.only and metal not in v.only:
            continue
        code = codes.get(metal, spec.code)
        p = pr.window_price(comext(code, v.partner), v.window, v.floor)
        frame = pr.excess(p, log_c)
        frame = frame[frame.index >= pd.Period(spec.start, "M")]
        if v.drop:
            mask = (frame.index >= pd.Period(v.drop[0], "M")) & (frame.index <= pd.Period(v.drop[1], "M"))
            frame.loc[mask] = np.nan
        metals[metal] = frame
        if v.name == "primary":
            all_p, cn = comext(code, PARTNER_ALL), comext(code, PARTNER_CN)
            extra[metal] = pd.DataFrame({"china_share": pr.china_share(all_p, cn, v.window),
                                         "spread_nonchina_china": pr.non_china_spread(all_p, cn, v.window)})
    idx = index_data(v.index)
    events, thr, flagged = ev.war_events(idx)
    inp = Inputs(metals=metals, shocks=ev.war_shocks(idx), war_events=events, sipri=sipri(), extra=extra)
    inp.extra.update({"war_threshold": thr, "war_flagged": flagged})
    return inp


def last_month(inp: Inputs) -> str:
    return str(max(df["e"].dropna().index.max() for df in inp.metals.values()))
