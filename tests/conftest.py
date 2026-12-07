"""Shared fixtures."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features.trackm import WEATHER_COLS
from src.utils import load_config


@pytest.fixture(scope="session")
def cfg() -> dict:
    return load_config("configs/phase1.yaml")


@pytest.fixture()
def synthetic_grid() -> pd.DataFrame:
    """A merged-like 10-min grid over 6 days with random sensors, holes and irrigation."""
    rng = np.random.default_rng(0)
    idx = pd.date_range("2025-06-01", periods=6 * 144, freq="10min", name="ts")
    g = pd.DataFrame(index=idx)
    for c in WEATHER_COLS:
        g[c] = rng.normal(20, 5, len(idx))
    g["ec"] = rng.uniform(100, 400, len(idx))
    g["ph"] = rng.uniform(5, 7, len(idx))
    sm = rng.uniform(30, 60, len(idx))
    sm[rng.random(len(idx)) < 0.4] = np.nan          # sparse probe
    g["soil_moisture"] = sm
    irr = np.zeros(len(idx))
    irr[rng.random(len(idx)) < 0.05] = 10.0
    g["irrigation_duration_minutes"] = irr
    return g
