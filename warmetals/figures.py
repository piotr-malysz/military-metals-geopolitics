"""The three figures of the README (PLAN.md, "Repository layout"): the excess price with events, the average path
after war events and after China's tightening events, and China's share of EU imports. Each figure's data are
written beside it as CSV (computed from Eurostat Comext and the GPR index)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import events as ev  # noqa: E402
from .analysis import Inputs  # noqa: E402
from .config import HOLDOUT_START  # noqa: E402

WAR = "#257de0"        # categorical slot 1: war events
CHINA = "#f47230"      # categorical slot 2: China's export measures (below 3:1 on white: always labelled)
INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
LINE = "#4d4d4d"
TITLES = {"tungsten": "Tungsten (tungstates, HS 284180)", "antimony": "Antimony (unwrought, HS 811010)"}


def _style(ax) -> None:
    ax.grid(axis="y", color=GRID, linewidth=1.0)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9, length=0)


def _t(idx: pd.PeriodIndex) -> np.ndarray:
    return idx.year + (idx.month - 0.5) / 12.0


def excess_with_events(inp: Inputs, out: Path) -> pd.DataFrame:
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.4), sharex=True)
    rows = []
    for ax, (metal, df) in zip(axes, inp.metals.items()):
        e = df["e"].dropna()
        level = 100 * (e - e[e.index < pd.Period(HOLDOUT_START, "M")].mean())
        ax.axvspan(2020.0, _t(e.index)[-1] + 0.1, color="#f4f4f4", lw=0)
        ax.text(2020.15, 0.97, "holdout", transform=ax.get_xaxis_transform(), color=INK2, fontsize=8, va="top")
        ax.plot(_t(level.index), level.to_numpy(), color=LINE, lw=1.6, solid_joinstyle="round")
        first = e.index[0]
        for m in inp.war_events:
            if m >= first:
                ax.axvline(_t(pd.PeriodIndex([m]))[0], color=WAR, lw=1.0, alpha=0.9, zorder=1)
        for m, sign in ev.china_events(metal):
            if m in level.index:
                x = _t(pd.PeriodIndex([m]))[0]
                ax.scatter([x], [level[m]], marker="^" if sign > 0 else "v", s=64, color=CHINA,
                           edgecolor="white", linewidth=1.5, zorder=3)
        ax.set_title(TITLES[metal], loc="left", fontsize=10.5, color=INK)
        ax.set_ylabel("excess price, log points\n(0 = 1999-2019 mean)", fontsize=9, color=INK2)
        _style(ax)
        rows.append(pd.DataFrame({"metal": metal, "month": level.index.astype(str), "excess_log_points": level}))
    fig.suptitle("Price EU importers paid for the military metal relative to copper and zinc", x=0.01, ha="left",
                 fontsize=12, color=INK, y=0.985)
    fig.text(0.01, 0.935, "blue lines: dated war events     orange ▲/▼: China tightens / eases exports", fontsize=9,
             color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return pd.concat(rows)


def average_paths(paths: pd.DataFrame, out: Path) -> pd.DataFrame:
    """Mean of e(t+k) - e(t-1) over events with a complete 12-month window."""
    ks = [str(k) for k in range(-3, 13)]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    rows = []
    for ax, metal in zip(axes, ("tungsten", "antimony")):
        p = paths[(paths["metal"] == metal) & (paths["series"] == "e")].drop_duplicates(["kind", "event"])
        p = p[p["12"].notna()]
        groups = (("war", p[p["kind"] == "war"], WAR, "war events"),
                  ("china", p[(p["kind"] == "china") & (p["sign"] > 0)], CHINA, "China tightens"))
        means = {kind: 100 * g[ks].mean() for kind, g, _, _ in groups if not g.empty}
        ends = {k: m.iloc[-1] for k, m in means.items()}
        label_y = dict(ends)
        if len(ends) == 2 and abs(ends["war"] - ends["china"]) < 14:        # keep the two labels apart
            hi, lo = sorted(ends, key=ends.get, reverse=True)
            mid = (ends[hi] + ends[lo]) / 2
            label_y[hi], label_y[lo] = mid + 7, mid - 7
        for kind, g, color, label in groups:
            if g.empty:
                continue
            mean = means[kind]
            x = np.arange(-3, 13)
            ax.plot(x, mean.to_numpy(), color=color, lw=2, solid_capstyle="round")
            ax.scatter([12], [mean.iloc[-1]], color=color, s=36, edgecolor="white", linewidth=1.5, zorder=3)
            ax.text(12.5, label_y[kind], f"{label}\n(n={len(g)})", ha="left", va="center", fontsize=9,
                    color=INK, linespacing=1.1)
            rows.append(pd.DataFrame({"metal": metal, "kind": kind, "events": " ".join(g["event"]),
                                      "k": x, "mean_change_log_points": mean.to_numpy()}))
        ax.axhline(0, color=INK2, lw=1)
        ax.axvline(-0.5, color=GRID, lw=1)
        ax.set_xticks([-3, 0, 3, 6, 9, 12])
        ax.set_xlim(-3.5, 17.5)
        ax.set_xlabel("months after the event", fontsize=9, color=INK2)
        ax.set_title(TITLES[metal], loc="left", fontsize=10.5, color=INK)
        _style(ax)
    axes[0].set_ylabel("change in the excess price since the month\nbefore, log points (mean over events)",
                       fontsize=9, color=INK2)
    fig.suptitle("Average path of the excess price after war events and after China's tightening measures",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return pd.concat(rows)


def china_share(inp: Inputs, out: Path, start: str = "2009-01") -> pd.DataFrame:
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True)
    rows = []
    for ax, metal in zip(axes, ("tungsten", "antimony")):
        sh = 100 * inp.extra[metal]["china_share"]
        sh = sh[sh.index >= pd.Period(start, "M")].dropna()
        ax.plot(_t(sh.index), sh.to_numpy(), color=LINE, lw=1.6)
        last_x, level = None, 0
        for m, sign in ev.china_events(metal):
            if m in sh.index:
                x = _t(pd.PeriodIndex([m]))[0]
                ax.scatter([x], [sh[m]], marker="^" if sign > 0 else "v", s=64,
                           color=CHINA, edgecolor="white", linewidth=1.5, zorder=3)
                level = 1 - level if last_x is not None and x - last_x < 1.0 else 0
                ax.text(x, 1.03 + 0.09 * level, str(m), transform=ax.get_xaxis_transform(), ha="center",
                        fontsize=8, color=INK2)
                last_x = x
        ax.set_ylim(0, 105)
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(2))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%d"))
        ax.set_title(TITLES[metal], loc="left", fontsize=10.5, color=INK)
        ax.set_ylabel("China's share, %", fontsize=9, color=INK2)
        _style(ax)
        rows.append(pd.DataFrame({"metal": metal, "month": sh.index.astype(str), "china_share_pct": sh.to_numpy()}))
    fig.suptitle("Did China's measures change where EU importers bought?", x=0.01, ha="left", fontsize=12,
                 color=INK, y=0.985)
    fig.text(0.01, 0.93, "China's share of the quantity the EU27 imports from outside the EU, three-month sums. "
             "Orange ▲/▼: China tightens / eases exports (month above the panel).", fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.935), h_pad=2.5)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return pd.concat(rows)


def make_all(inp: Inputs, paths: pd.DataFrame, folder: Path = Path("figures")) -> list[Path]:
    (folder / "data").mkdir(parents=True, exist_ok=True)
    made = []
    for name, fn in (("fig1_excess_price", lambda o: excess_with_events(inp, o)),
                     ("fig2_average_paths", lambda o: average_paths(paths, o)),
                     ("fig3_china_share", lambda o: china_share(inp, o))):
        png = folder / f"{name}.png"
        fn(png).to_csv(folder / "data" / f"{name}.csv", index=False, float_format="%.4f")
        made.append(png)
    return made
