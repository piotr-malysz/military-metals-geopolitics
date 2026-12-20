"""The holdout is scored once: a second run needs --force."""

from __future__ import annotations

import subprocess
from datetime import datetime, timezone
from pathlib import Path

from .config import SCORE_ONCE


class AlreadyScored(RuntimeError):
    pass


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
                            "a rerun needs --force")


def mark_scored(sample: str, results: Path = Path("results"), note: str = "") -> None:
    if sample in SCORE_ONCE:
        results.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with marker(sample, results).open("a") as fh:
            fh.write(f"commit {commit()} at {stamp}{(' - ' + note) if note else ''}\n")
