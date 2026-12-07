"""Append-only logs: reports/results.csv (every run) and reports/test_log.csv (every test evaluation)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from src.utils import git_commit


def _append(path: Path, rows: list[dict]) -> None:
    new = pd.DataFrame(rows)
    if path.exists():
        old = pd.read_csv(path)
        new = pd.concat([old, new], ignore_index=True, sort=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    new.to_csv(path, index=False)


def stamp(rows: list[dict], config_file: str) -> list[dict]:
    """Add timestamp, git commit and config file to each row."""
    now = datetime.now().isoformat(timespec="seconds")
    commit = git_commit()
    return [{"timestamp": now, "git_commit": commit, "config_file": config_file} | r for r in rows]


def append_results(path: Path, rows: list[dict], config_file: str) -> None:
    """Append run rows to results.csv."""
    _append(path, stamp(rows, config_file))


def append_test_log(path: Path, rows: list[dict], config_file: str) -> None:
    """Append test-set evaluations to test_log.csv."""
    _append(path, stamp(rows, config_file))


def test_already_logged(path: Path, phase_tag: str) -> bool:
    """True if a test evaluation with this tag was already logged (guards rule 2)."""
    if not path.exists():
        return False
    log = pd.read_csv(path)
    return "phase_tag" in log.columns and (log["phase_tag"] == phase_tag).any()
