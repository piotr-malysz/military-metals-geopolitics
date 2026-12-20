"""Command line: warmetals data | run --sample research | run --sample holdout [--force] | figures."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis, checks, data, figures, guard, pipeline
from . import events as ev
from .config import (
    CONTROLS,
    EXPECTED_WAR_EVENTS,
    H2_START,
    HOLDOUT_ALPHA,
    HOLDOUT_START,
    METALS,
    PARTNER_ALL,
    PARTNER_CN,
    RESEARCH,
    SEED,
)
from .prices import floor_quantity, window_price

RESULTS = Path("results")


def _write(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, float_format="%.6g")


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if np.isnan(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Period):
        return str(x)
    return x


def cmd_data(args) -> None:
    rows = []
    for code in [m.code for m in METALS.values()] + [c for m in METALS.values() for c in m.sensitivity_codes] + \
            list(CONTROLS.values()):
        for partner in (PARTNER_ALL, PARTNER_CN):
            df = data.load_comext(code, partner, refresh=args.refresh)
            rows.append({"series": f"comext {code} {partner}", "first": str(df.index.min()),
                         "last": str(df.index.max()), "months": len(df)})
    for name, df in (("GPR", data.load_gpr(args.refresh)), ("AI-GPR", data.load_ai_gpr(args.refresh)),
                     ("World Bank", data.load_worldbank(args.refresh))):
        rows.append({"series": name, "first": str(df.index.min()), "last": str(df.index.max()), "months": len(df)})
    fx = data.load_eurusd(args.refresh)
    rows.append({"series": "ECB USD/EUR", "first": str(fx.index.min()), "last": str(fx.index.max()),
                 "months": len(fx)})
    sp = data.load_sipri(args.refresh)
    rows.append({"series": "SIPRI world", "first": str(sp.index.min()), "last": str(sp.index.max()),
                 "months": len(sp)})
    data.load_ucdp(args.refresh)
    for code in ("284180", "811010", "261100"):
        data.load_oecd(code, args.refresh)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"\nManifest: {data.MANIFEST}")


def _sensitivities(sample: tuple[str, str], rng, holdout: bool) -> pd.DataFrame:
    rows = []
    for v in pipeline.SENSITIVITIES:
        if v.drop and not holdout:
            continue        # the pandemic months lie in the holdout
        inp = pipeline.build(v)
        h1 = analysis.h1(inp, sample, holdout=holdout, alpha=HOLDOUT_ALPHA if holdout else 0.05)
        h3 = analysis.h3(inp, sample, rng, holdout=holdout, alpha=HOLDOUT_ALPHA if holdout else 0.05)
        for _, r in h1.iterrows():
            rows.append({"variant": v.name, "test": f"H1 {r['component']}", "metal": r["metal"], "stat": r["coef"],
                         "p": r["p"], "p_holm": r["p_holm"], "n": r["n"]})
        for _, r in h3.iterrows():
            rows.append({"variant": v.name, "test": "H3 d", "metal": r["metal"], "stat": r["d"], "p": r["p"],
                         "p_holm": r["p_holm"], "n": r["n"]})
    return pd.DataFrame(rows)


def run_research(args) -> dict:
    out = RESULTS / "research"
    rng = np.random.default_rng(SEED)
    t0 = time.time()
    inp = pipeline.build()
    events, thr, flagged = inp.war_events, inp.extra["war_threshold"], inp.extra["war_flagged"]
    _write(pd.DataFrame({"event": [str(m) for m in events]}), out / "war_events.csv")
    expected = ev.check_expected(events, EXPECTED_WAR_EVENTS)
    _write(expected, out / "war_events_expected.csv")

    h1 = analysis.h1(inp, RESEARCH)
    _write(h1, out / "h1.csv")
    _write(analysis.responses(inp, RESEARCH), out / "responses.csv")
    h3 = analysis.h3(inp, RESEARCH, rng)
    _write(h3, out / "h3.csv")
    h2 = analysis.h2(inp, H2_START, RESEARCH[1], rng)
    _write(h2, out / "h2_design.csv")
    h4 = analysis.h4(inp, last_outcome_year=int(RESEARCH[1][:4]))
    _write(h4, out / "h4_design.csv")
    _write(analysis.event_paths(inp, RESEARCH), out / "event_paths.csv")
    print(f"tests done in {time.time() - t0:.0f}s", flush=True)

    p1 = analysis.power_h1(inp, rng)
    _write(p1, out / "power_h1.csv")
    print(f"power H1 done in {time.time() - t0:.0f}s", flush=True)
    p3 = analysis.power_h3(inp, rng)
    _write(p3, out / "power_h3.csv")
    print(f"power H3 done in {time.time() - t0:.0f}s", flush=True)

    sens = _sensitivities(RESEARCH, rng, holdout=False)
    _write(sens, out / "sensitivities.csv")
    print(f"sensitivities done in {time.time() - t0:.0f}s", flush=True)

    tung = pipeline.comext(METALS["tungsten"].code, PARTNER_ALL)
    usgs = checks.usgs_check(data.load_usgs(), window_price(tung))
    fm = checks.fastmarkets_check(tung, data.load_eurusd())
    _write(fm, out / "check_fastmarkets.csv")
    homog = checks.homogeneity_check()
    _write(homog, out / "check_homogeneity.csv")
    ucdp = checks.ucdp_check(data.load_ucdp(), events)
    _write(ucdp, out / "check_ucdp.csv")
    oecd = checks.oecd_check({"tungstates": "284180", "antimony unwrought": "811010", "tungsten ores": "261100"})
    _write(oecd, out / "check_oecd_inventory.csv")

    summary = {
        "sample": "research", "window": RESEARCH, "commit": guard.commit(),
        "war_threshold": thr, "war_flagged_months": [str(m) for m in flagged],
        "war_events": [str(m) for m in events], "expected_missed": expected.loc[~expected["flagged"], "expected"].tolist(),
        "h1": h1.to_dict("records"), "h3": h3.to_dict("records"), "h2_design": h2.to_dict("records"),
        "h4_design": h4.to_dict("records"), "check_usgs": usgs,
        "floors_kg": {m: floor_quantity(pipeline.comext(METALS[m].code, PARTNER_ALL)) for m in METALS},
        "seconds": round(time.time() - t0),
        "data_manifest_sha256": data.sha256_of(data.MANIFEST.read_bytes()) if data.MANIFEST.exists() else None,
    }
    (out / "summary.json").write_text(json.dumps(_jsonable(summary), indent=2) + "\n")
    return summary


def run_holdout(args) -> dict:
    guard.require_unscored("holdout", force=args.force)
    out = RESULTS / "holdout"
    rng = np.random.default_rng(SEED + 1)
    inp = pipeline.build()
    last = pipeline.last_month(inp)
    sample = (HOLDOUT_START, last)
    h1 = analysis.h1(inp, sample, alpha=HOLDOUT_ALPHA, holdout=True)
    _write(h1, out / "h1.csv")
    _write(analysis.responses(inp, sample), out / "responses.csv")
    h3 = analysis.h3(inp, sample, rng, alpha=HOLDOUT_ALPHA, holdout=True)
    _write(h3, out / "h3.csv")
    h2 = analysis.h2(inp, H2_START, last, rng)
    _write(h2, out / "h2.csv")
    h4 = pd.concat([analysis.h4(inp, int(last[:4])), analysis.h4(inp, int(last[:4]), "nato_europe_growth")])
    _write(h4, out / "h4.csv")
    _write(analysis.event_paths(inp, sample), out / "event_paths.csv")
    _write(_sensitivities(sample, rng, holdout=True), out / "sensitivities.csv")
    summary = {"sample": "holdout", "window": sample, "commit": guard.commit(),
               "war_events": [str(m) for m in inp.war_events if str(m) >= HOLDOUT_START],
               "h1": h1.to_dict("records"), "h3": h3.to_dict("records"), "h2": h2.to_dict("records"),
               "h4": h4.to_dict("records")}
    (out / "summary.json").write_text(json.dumps(_jsonable(summary), indent=2) + "\n")
    guard.mark_scored("holdout", note=args.reason or "")
    return summary


def cmd_run(args) -> None:
    guard.require_registered()
    res = run_research(args) if args.sample == "research" else run_holdout(args)
    print(json.dumps(_jsonable({k: res[k] for k in ("h1", "h3") if k in res}), indent=1)[:4000])


def cmd_figures(args) -> None:
    paths = pd.concat([pd.read_csv(RESULTS / s / "event_paths.csv") for s in ("research", "holdout")
                       if (RESULTS / s / "event_paths.csv").exists()])
    for png in figures.make_all(pipeline.build(), paths):
        print(png)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="warmetals")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("data", help="download the data and show coverage")
    d.add_argument("--refresh", action="store_true")
    d.set_defaults(func=cmd_data)
    r = sub.add_parser("run", help="run the registered tests on a sample")
    r.add_argument("--sample", choices=["research", "holdout"], required=True)
    r.add_argument("--force", action="store_true", help="rerun a scored sample (log it in PLAN.md first)")
    r.add_argument("--reason", default="", help="why a scored sample is rerun")
    r.set_defaults(func=cmd_run)
    f = sub.add_parser("figures", help="draw the README figures from the results")
    f.set_defaults(func=cmd_figures)
    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
