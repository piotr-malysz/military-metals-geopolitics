"""Guards that keep the run honest (PLAN.md, "Code guards"): no test while the plan is a draft, and the holdout
scored once."""

from __future__ import annotations

import subprocess
from datetime import datetime, timezone
from pathlib import Path

from .config import SCORE_ONCE


class PlanNotRegistered(RuntimeError):
    pass


class AlreadyScored(RuntimeError):
    pass


def first_paragraph(plan: Path) -> str:
    lines = plan.read_text(encoding="utf-8").splitlines()
    para, started = [], False
    for ln in (x for x in lines if not x.startswith("#")):
        if ln.strip():
            para.append(ln)
            started = True
        elif started:
            break
    return " ".join(para)


def is_registered(plan: Path = Path("PLAN.md")) -> bool:
    return plan.exists() and not first_paragraph(plan).lstrip().startswith("**DRAFT")


def require_registered(plan: Path = Path("PLAN.md")) -> None:
    if not plan.exists():
        raise PlanNotRegistered(f"{plan} not found")
    if not is_registered(plan):
        raise PlanNotRegistered(f"{plan.name} is still a draft: register it first")


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def marker(sample: str, results: Path = Path("results")) -> Path:
    return results / f".scored_{sample}"


def require_unscored(sample: str, force: bool = False, results: Path = Path("results")) -> None:
    if sample in SCORE_ONCE and marker(sample, results).exists() and not force:
        raise AlreadyScored(f"{sample} was scored already ({marker(sample, results).read_text().strip()}); "
                            "a rerun needs --force and an entry under 'Added after the first run'")


def mark_scored(sample: str, results: Path = Path("results"), note: str = "") -> None:
    if sample in SCORE_ONCE:
        results.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with marker(sample, results).open("a") as fh:
            fh.write(f"commit {commit()} at {stamp}{(' - ' + note) if note else ''}\n")
