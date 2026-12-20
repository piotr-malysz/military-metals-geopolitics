"""Every parameter fixed by the registered plan (PLAN.md, registered on 2026-12-20). Nothing here is tuned on results."""

from __future__ import annotations

from dataclasses import dataclass

# ----------------------------------------------------------------------------------------------------------- samples

RESEARCH = ("1999-01", "2019-12")
HOLDOUT_START = "2020-01"
H2_START = "2009-01"
SD_WINDOW = RESEARCH          # shocks are divided by their standard deviation over these months
SCORE_ONCE = {"holdout"}


# ------------------------------------------------------------------------------------------------------------ metals

@dataclass(frozen=True)
class Metal:
    code: str                      # HS6 code of the primary price
    sensitivity_codes: tuple[str, ...]
    start: str                     # first month of the research sample


METALS = {
    "tungsten": Metal("284180", ("261100", "810194"), "1999-01"),
    "antimony": Metal("811010", ("282580",), "2002-01"),
}
CONTROLS = {"copper": "740311", "zinc": "790111"}
CN8 = {"tungsten": "28418000", "antimony": "81101000"}   # homogeneity check: the CN8 code under each HS6 code

REPORTER = "EU27_2020"          # the fixed EU27 aggregate ("EU" in Comext changes composition, the UK until 2020)
PARTNER_ALL = "EXT_EU27_2020"   # all partners outside the EU27
PARTNER_CN = "CN"

WINDOW = 3                      # months in the value-weighted price
FLOOR_SHARE = 0.10              # of the median window quantity in the research sample


# ----------------------------------------------------------------------------------------------------------- events

SHOCK_LOOKBACK = 12             # s_t = log x_t - mean(log x_{t-12..t-1})
WAR_PERCENTILE = 97.5           # of the research-sample shock to the total GPR index
MERGE_MONTHS = 6                # events within 6 months of each other are merged into the first
EXPECTED_WAR_EVENTS = ("1999-03", "2001-10", "2003-03", "2008-08", "2014-03", "2022-02", "2023-10", "2025-06")


@dataclass(frozen=True)
class ChinaEvent:
    month: str
    metal: str                  # "tungsten", "antimony" or "both"
    sign: int
    measure: str


CHINA_EVENTS = (
    ChinaEvent("2014-12", "tungsten", -1, "export quotas abolished from 2015-01-01 (WTO DS431-433)"),
    ChinaEvent("2015-04", "tungsten", -1, "export duties abolished from 2015-05-01"),
    ChinaEvent("2016-10", "antimony", -1, "no antimony in the 2017 export quotas (MOFCOM 60/2016)"),
    ChinaEvent("2024-08", "antimony", +1, "export licensing, MOFCOM/GAC 33/2024, effective 2024-09-15"),
    ChinaEvent("2024-12", "antimony", +1, "exports to the US not licensed in principle, MOFCOM 46/2024"),
    ChinaEvent("2025-02", "tungsten", +1, "export licensing incl. APT, MOFCOM/GAC 10/2025"),
    ChinaEvent("2025-11", "antimony", -1, "US clause of 46/2024 suspended, MOFCOM 72/2025"),
    ChinaEvent("2026-07", "both", +1, "14 EU entities on the export-control list, MOFCOM 30/2026"),
)
CHINA_LAGS = 4                  # dummies for months t-3 .. t

# Sanctions touching metal producers, listed beside the war events they follow (PLAN.md, "Events").
SANCTIONS = (
    ("2022-02", "EU and US sanctions on Russia after the invasion (first EU packages 23 February - 15 March 2022)"),
    ("2026-07", "China's export-control list of 14 EU entities, a reply to the EU's 21st package on Russia"),
)


# ------------------------------------------------------------------------------------------------------------ tests

HORIZONS = tuple(range(13))
H1_HORIZON = 3
H3_SHORT, H3_LONG = 3, 12
AR_LAGS = 3                     # lags of the monthly change in e
WAR_LAGS_H2 = 3                 # s(threats), s(acts) at lags 0..3 in H2
ALPHA = 0.05
HOLDOUT_ALPHA = 0.10
N_PERM = 10_000
N_BOOT = 2_000
BLOCK_MEAN = 6
H4_MIN_MONTHS = 9
H4_NW_LAGS = 2
MDE_SE = 2.49                   # 80% power, one-sided 5%

POWER_SIMS = 500
POWER_PERM = 1_000
H1_DELTAS = (0.05, 0.10)
H3_PREMIA = (0.10, 0.20)
H3_FADES = (0.5, 1.0)

SEED = 20261220


# ------------------------------------------------------------------------------------------------------------ checks

USGS_CHECK = {"concentrate": ("2003-01", "2009-12"), "apt": ("2010-01", "2019-12")}
USGS_MIN_QUARTERS = 20
USGS_MIN_CORR = 0.3

# Fastmarkets, tungsten APT 88.5% WO3 min cif Rotterdam and Baltimore duty-free, $/mtu WO3, from its public article
# "Tungsten markets navigate challenging times as 2026 ends" (fastmarkets.com, December 2026). April 24, 2026: only
# the top of the range was given.
FASTMARKETS_SOURCE = ("https://www.fastmarkets.com/insights/tungsten-markets-navigate-challenging-times-as-2026-ends-"
                      "headwinds-tailwinds-on-the-horizon-2027-preview/")
FASTMARKETS_POINTS = (
    ("2024-12-06", 325.0, 338.0),
    ("2025-12-05", 740.0, 800.0),
    ("2026-04-24", None, 3320.0),
    ("2026-12-04", 2600.0, 2930.0),
)
APT_WO3 = 0.885                 # WO3 share of APT; 1 mtu = 10 kg WO3

PANDEMIC = ("2020-03", "2020-06")

# European NATO members (2025) as named in the SIPRI file, for the H4 sensitivity.
NATO_EUROPE = (
    "Albania", "Belgium", "Bulgaria", "Croatia", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany",
    "Greece", "Hungary", "Iceland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Montenegro", "Netherlands",
    "North Macedonia", "Norway", "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden",
    "Türkiye", "United Kingdom",
)
