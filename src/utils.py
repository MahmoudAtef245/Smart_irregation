"""Shared helpers: project paths, YAML config loading, seeding and git metadata."""
from __future__ import annotations

import os
import random
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import yaml

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML file. Relative paths are resolved against the project root."""
    p = Path(path)
    if not p.is_absolute():
        p = PROJECT_ROOT / p
    with p.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a run config and attach the resolved path table under key ``paths``.

    Every entry of the paths config becomes an absolute :class:`Path`.
    """
    cfg = load_yaml(path)
    paths_cfg = load_yaml(cfg.get("paths_config", "configs/paths.yaml"))
    cfg["paths"] = {k: PROJECT_ROOT / v for k, v in paths_cfg.items()}
    cfg["config_file"] = str(Path(path).as_posix())
    return cfg


def set_seeds(seed: int) -> None:
    """Seed Python, NumPy and the hash seed. Framework seeds are passed to estimators."""
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)


def git_commit() -> str:
    """Return the short hash of HEAD, or ``'nogit'`` when unavailable."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=PROJECT_ROOT, capture_output=True, text=True, check=True,
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "nogit"
