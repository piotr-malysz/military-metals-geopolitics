"""Data sources. Every file is downloaded at run time into data/ and recorded with its SHA-256 in data/manifest.json;
nothing is redistributed. Parsing is kept apart from downloading so that the tests run on small fixtures offline."""

from __future__ import annotations

import hashlib
import io
import json
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .config import NATO_EUROPE, PARTNER_ALL, REPORTER

DATA_DIR = Path("data")
MANIFEST = DATA_DIR / "manifest.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

COMEXT = "https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409"
GPR_URL = "https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls"
AI_GPR_URL = "https://www.matteoiacoviello.com/ai_gpr_files/ai_gpr_data_daily.csv"
SIPRI_URL = "https://www.sipri.org/sites/default/files/SIPRI-Milex-data-1949-2025_v1.2.xlsx"
WB_PAGE = "https://www.worldbank.org/en/research/commodity-markets"
ECB_URL = "https://data-api.ecb.europa.eu/service/data/EXR/M.USD.EUR.SP00.A?format=csvdata&startPeriod=1999-01"
UCDP_URL = "https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip"
USGS_ARCHIVE = "https://apps.usgs.gov/minerals-information-archives/tungsten/"
OECD_URL = ("https://sdmx.oecd.org/public/rest/data/OECD.TAD.ADM,DSD_QDD_TAD_EXP_RESTRIC@DF_QDD_TAD_EXP_RESTRIC,/"
            "CHN.HS07_{code}...?dimensionAtObservation=AllDimensions")


# --------------------------------------------------------------------------------------------------- bookkeeping

def sha256_of(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def record(name: str, source: str, payload: bytes, manifest: Path | None = None) -> str:
    manifest = MANIFEST if manifest is None else manifest
    manifest.parent.mkdir(parents=True, exist_ok=True)
    entries = json.loads(manifest.read_text()) if manifest.exists() else {}
    digest = sha256_of(payload)
    entries[name] = {"source": source, "sha256": digest, "bytes": len(payload),
                     "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    manifest.write_text(json.dumps(entries, indent=2, sort_keys=True) + "\n")
    return digest


def http_get(url: str, timeout: float = 120.0, attempts: int = 5, headers: dict | None = None) -> bytes:
    """GET with a browser user agent, retried on server errors and dropped connections (the Comext API answers
    some requests with a transient error 500)."""
    hdrs = {"User-Agent": UA}
    hdrs.update(headers or {})
    for i in range(attempts):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=hdrs), timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or i == attempts - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if i == attempts - 1:
                raise
        time.sleep(3.0 * (i + 1))
    raise RuntimeError("unreachable")


def cached(name: str, url: str, refresh: bool = False, validate=None, headers: dict | None = None) -> bytes:
    path = DATA_DIR / name
    if path.exists() and not refresh:
        return path.read_bytes()
    for i in range(4):
        payload = http_get(url, headers=headers)
        if validate is None or validate(payload):
            break
        time.sleep(5.0 * (i + 1))
    else:
        raise RuntimeError(f"{name}: the source kept returning an invalid file")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    record(name, url, payload)
    return payload


def month_index(start: str, end: str) -> pd.PeriodIndex:
    return pd.period_range(start, end, freq="M")


# ------------------------------------------------------------------------------------------------------- Comext

def comext_url(product: str, partner: str, reporter: str = REPORTER) -> str:
    return (f"{COMEXT}?freq=M&reporter={reporter}&partner={partner}&product={product}&flow=1"
            "&indicators=VALUE_IN_EUROS&indicators=QUANTITY_IN_100KG&sinceTimePeriod=1988-01")


def _comext_ok(payload: bytes) -> bool:
    try:
        return "value" in json.loads(payload)
    except ValueError:
        return False


def parse_comext(payload: bytes) -> pd.DataFrame:
    """JSON-stat from the Comext API -> monthly value (EUR) and quantity (kg); months without a record are absent."""
    d = json.loads(payload)
    sizes, ids = d["size"], d["id"]
    stride = [1] * len(sizes)
    for k in range(len(sizes) - 2, -1, -1):
        stride[k] = stride[k + 1] * sizes[k + 1]
    pos = {dim: i for i, dim in enumerate(ids)}
    times = d["dimension"]["time"]["category"]["index"]
    inds = d["dimension"]["indicators"]["category"]["index"]
    rows = {}
    for t, ti in times.items():
        vals = {}
        for ind, ii in inds.items():
            key = str(ii * stride[pos["indicators"]] + ti * stride[pos["time"]])
            vals[ind] = d["value"].get(key)
        if vals.get("VALUE_IN_EUROS") is not None and vals.get("QUANTITY_IN_100KG") is not None:
            rows[pd.Period(t, "M")] = (float(vals["VALUE_IN_EUROS"]), 100.0 * float(vals["QUANTITY_IN_100KG"]))
    out = pd.DataFrame.from_dict(rows, orient="index", columns=["value_eur", "qty_kg"]).sort_index()
    out.index = pd.PeriodIndex(out.index, freq="M")
    return out


def load_comext(product: str, partner: str = PARTNER_ALL, refresh: bool = False) -> pd.DataFrame:
    name = f"comext_{product}_{partner}.json"
    return parse_comext(cached(name, comext_url(product, partner), refresh, validate=_comext_ok))


# ---------------------------------------------------------------------------------------------------------- GPR

def parse_gpr(payload: bytes) -> pd.DataFrame:
    x = pd.read_excel(io.BytesIO(payload))
    x = x[["month", "GPR", "GPRT", "GPRA"]].dropna()
    x.index = pd.PeriodIndex(pd.to_datetime(x.pop("month")), freq="M")
    return x.astype(float)


def load_gpr(refresh: bool = False) -> pd.DataFrame:
    return parse_gpr(cached("data_gpr_export.xls", GPR_URL, refresh))


def parse_ai_gpr(payload: bytes) -> pd.DataFrame:
    """Daily AI-GPR -> monthly means of the total, threats and acts components (the plan's sensitivity)."""
    x = pd.read_csv(io.BytesIO(payload), usecols=["Date", "GPR_AI", "THREATS_GPR_AI", "ACTS_GPR_AI"])
    x["month"] = pd.PeriodIndex(pd.to_datetime(x.pop("Date")), freq="M")
    m = x.groupby("month").mean()
    m.columns = ["GPR", "GPRT", "GPRA"]
    return m.astype(float)


def load_ai_gpr(refresh: bool = False) -> pd.DataFrame:
    return parse_ai_gpr(cached("ai_gpr_data_daily.csv", AI_GPR_URL, refresh))


# -------------------------------------------------------------------------------------------------------- SIPRI

def parse_sipri(payload: bytes) -> pd.DataFrame:
    """World military spending (constant 2024 US$ bn, 'Regional totals') and the growth of European NATO members'
    spending (constant 2024 US$ m, countries present in both years)."""
    reg = pd.read_excel(io.BytesIO(payload), "Regional totals", header=None)
    hdr = reg.index[reg[0].astype(str).str.strip() == "Region"][0]
    years = reg.loc[hdr]
    world = reg.loc[reg[0].astype(str).str.strip() == "World"].iloc[0]
    w = {int(y): pd.to_numeric(world[c], errors="coerce") for c, y in years.items()
         if isinstance(y, (int, float)) and not pd.isna(y) and float(y).is_integer()}
    world_s = pd.Series(w, dtype=float).sort_index()

    cty = pd.read_excel(io.BytesIO(payload), "Constant (2024) US$", header=None)
    hdr = cty.index[cty[0].astype(str).str.strip() == "Country"][0]
    cols = {c: int(y) for c, y in cty.loc[hdr].items() if isinstance(y, (int, float)) and not pd.isna(y)
            and float(y).is_integer() and y > 1900}
    names = cty[0].astype(str).str.strip()
    missing = [n for n in NATO_EUROPE if n not in set(names)]
    if missing:
        raise ValueError(f"SIPRI file lacks rows for {missing}")
    block = cty.loc[names.isin(NATO_EUROPE), list(cols)].apply(pd.to_numeric, errors="coerce")
    block.columns = list(cols.values())
    growth = {}
    for y in block.columns[1:]:
        both = block[[y - 1, y]].dropna()
        if len(both):
            growth[y] = float(np.log(both[y].sum() / both[y - 1].sum()))
    out = pd.DataFrame({"world": world_s})
    out["world_growth"] = np.log(out["world"]).diff()
    out["nato_europe_growth"] = pd.Series(growth)
    return out


def load_sipri(refresh: bool = False) -> pd.DataFrame:
    return parse_sipri(cached("sipri_milex.xlsx", SIPRI_URL, refresh))


# ------------------------------------------------------------------------------------- World Bank and the ECB

def worldbank_url() -> str:
    page = http_get(WB_PAGE).decode("utf-8", "replace")
    m = re.search(r"https://thedocs\.worldbank\.org[^\"']*CMO-Historical-Data-Monthly\.xlsx", page)
    if not m:
        raise RuntimeError("World Bank page: link to CMO-Historical-Data-Monthly.xlsx not found")
    return m.group(0)


def parse_worldbank(payload: bytes) -> pd.DataFrame:
    x = pd.read_excel(io.BytesIO(payload), "Monthly Prices", header=None)
    names = x.iloc[4]
    pick = {"copper": names[names == "Copper"].index[0], "zinc": names[names == "Zinc"].index[0]}
    body = x.iloc[6:]
    body = body[body[0].astype(str).str.match(r"^\d{4}M\d{2}$")]
    idx = pd.PeriodIndex([pd.Period(f"{s[:4]}-{s[5:]}", "M") for s in body[0]], freq="M")
    return pd.DataFrame({k: pd.to_numeric(body[c], errors="coerce").to_numpy() for k, c in pick.items()}, index=idx)


def load_worldbank(refresh: bool = False) -> pd.DataFrame:
    path = DATA_DIR / "wb_cmo_monthly.xlsx"
    if path.exists() and not refresh:
        return parse_worldbank(path.read_bytes())
    return parse_worldbank(cached("wb_cmo_monthly.xlsx", worldbank_url(), True))


def parse_ecb(payload: bytes) -> pd.Series:
    x = pd.read_csv(io.BytesIO(payload), usecols=["TIME_PERIOD", "OBS_VALUE"])
    s = pd.Series(x["OBS_VALUE"].astype(float).to_numpy(), index=pd.PeriodIndex(x["TIME_PERIOD"], freq="M"))
    return s.rename("usd_per_eur")


def load_eurusd(refresh: bool = False) -> pd.Series:
    return parse_ecb(cached("ecb_usd_eur_monthly.csv", ECB_URL, refresh))


# --------------------------------------------------------------------------------------------------------- UCDP

def parse_ucdp(payload: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        name = [n for n in z.namelist() if n.endswith(".csv")][0]
        return pd.read_csv(z.open(name))


def load_ucdp(refresh: bool = False) -> pd.DataFrame:
    return parse_ucdp(cached("ucdp_prio_acd.zip", UCDP_URL, refresh))


# ------------------------------------------------------------------------------------------------ OECD Inventory

def parse_oecd(payload: bytes) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(payload))


def load_oecd(code: str, refresh: bool = False) -> pd.DataFrame:
    return parse_oecd(cached(f"oecd_inventory_chn_{code}.csv", OECD_URL.format(code=code), refresh,
                             headers={"Accept": "application/vnd.sdmx.data+csv; charset=utf-8"}))


# ------------------------------------------------------------------------------------------- USGS monthly reports

MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"], start=1)}
_MONTH_RE = "(" + "|".join(MONTHS) + ")"
_PRICE_MONTH = [
    re.compile(r"prices?\s+(?:\w+\s+){0,6}?for\s+" + _MONTH_RE + r"(?:\s+\d{1,2}\s*[-–]\s*\d{1,2},)?\s+(\d{4})",
               re.I | re.S),
    re.compile(r"for\s+" + _MONTH_RE + r"(?:\s+\d{1,2}\s*[-–]\s*\d{1,2},)?\s+(\d{4})[^.]{0,80}?(?:prices|are\s+"
               r"listed|are\s+as\s+follows)", re.I | re.S),
    re.compile(r"The\s+" + _MONTH_RE + r"\s+(\d{4})\s+monthly\s+average\s+price", re.I | re.S),
]

def pdf_text(payload: bytes) -> str:
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", "-layout", "-", "-"], input=payload, capture_output=True, check=False)
        if out.returncode == 0:
            return out.stdout.decode("utf-8", "replace")
    from pypdf import PdfReader  # pragma: no cover - fallback when poppler is absent
    return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(payload)).pages)


def _columns(text: str) -> str:
    """The reports are set in two columns; the right column holds the prices. Lines are split at the widest run of
    spaces after column 40 and the right halves are read first, then the left ones."""
    left, right = [], []
    for line in text.splitlines():
        m = re.search(r"\s{3,}(?=\S)", line[40:]) if len(line) > 40 else None
        if m:
            cut = 40 + m.end()
            left.append(line[:cut].rstrip())
            right.append(line[cut:])
        else:
            left.append(line)
    return "\n".join(right) + "\n" + "\n".join(left)


_TOKENS = re.compile(
    r"(?P<month>^[ \t]*" + _MONTH_RE + r"[ \t]*:[ \t]*$)"
    r"|(?P<apt>paratungstate[^:\n]{0,40}:)"
    r"|(?P<conc>Concentrates?:)"
    r"|(?P<pair>Low\s*[—–-]+\s*\$\s*(?P<lo>[\d,.]+)\s*/\s*metric\s+ton\s+unit.*?High\s*[—–-]+\s*\$\s*"
    r"(?P<hi>[\d,.]+)\s*/\s*metric\s+ton\s+unit)",
    re.I | re.S | re.M)


def _num(x: str) -> float:
    return float(x.replace(",", "").rstrip("."))


def parse_mis_text(text: str, report: str | None = None) -> list[dict]:
    """Low and high prices ($/mtu WO3) for APT (U.S. free market) and concentrates, by the month they refer to,
    from the text of one report. Single-month reports name the month in a sentence ("prices for December 2016");
    reports covering several months put each month under its own heading ("August:"), whose year is taken from
    the report month."""
    page = text.split("TABLE 1")[0]
    cols = _columns(page)
    flat = re.sub(r"[ \t]+", " ", cols)
    toks = list(_TOKENS.finditer(cols))
    heads = [t for t in toks if t.group("month")]
    recs: dict[str, dict] = {}

    def slot(month: str) -> dict:
        return recs.setdefault(month, {"month": month, "apt_low": None, "apt_high": None, "conc_low": None,
                                       "conc_high": None})

    if heads and report:
        ry, rm = int(report[:4]), int(report[5:7])
        month, product = None, None
        for t in toks:
            if t.group("month"):
                mn = MONTHS[t.group(2).lower()]
                month = f"{ry + (1 if mn < rm - 1 else 0):04d}-{mn:02d}"
            elif t.group("apt"):
                product = "apt"
            elif t.group("conc"):
                product = "conc"
            elif t.group("pair") and month and product:
                r = slot(month)
                if r[f"{product}_low"] is None:
                    r[f"{product}_low"], r[f"{product}_high"] = _num(t.group("lo")), _num(t.group("hi"))
        return sorted(recs.values(), key=lambda r: r["month"])

    month = None
    for rx in _PRICE_MONTH:
        m = rx.search(flat)
        if m:
            month = f"{int(m.group(2)):04d}-{MONTHS[m.group(1).lower()]:02d}"
            break
    r = {"month": month, "apt_low": None, "apt_high": None, "conc_low": None, "conc_high": None}
    product = None
    for t in toks:
        if t.group("apt"):
            product = "apt"
        elif t.group("conc"):
            product = "conc"
        elif t.group("pair"):
            p = product or ("conc" if re.search(r"concentrates?", flat, re.I) else None)
            if p and r[f"{p}_low"] is None:
                r[f"{p}_low"], r[f"{p}_high"] = _num(t.group("lo")), _num(t.group("hi"))
    return [r]


def usgs_report_names(index_html: str, first: str, last: str) -> dict[str, str]:
    names = {}
    for m in re.finditer(r'href="(mis-(\d{6})(?:_\d{2})*-tungs\.pdf)"', index_html, re.I):
        ym = f"{m.group(2)[:4]}-{m.group(2)[4:]}"
        if first <= ym <= last:
            names[ym] = m.group(1)
    return names


def load_usgs(first: str = "2003-01", last: str = "2019-12", refresh: bool = False) -> pd.DataFrame:
    """Parses every monthly tungsten report of the range. The result is indexed by the month the prices refer to,
    which is not always the report month."""
    index_html = cached("usgs_tungsten_archive.html", USGS_ARCHIVE, refresh).decode("utf-8", "replace")
    rows = []
    for ym, fname in sorted(usgs_report_names(index_html, first, last).items()):
        payload = cached(f"usgs_mis/{fname.lower()}", USGS_ARCHIVE + fname, refresh,
                         validate=lambda p: p[:4] == b"%PDF")
        for r in parse_mis_text(pdf_text(payload), ym):
            r["report"] = ym
            rows.append(r)
    df = pd.DataFrame(rows)
    return df
