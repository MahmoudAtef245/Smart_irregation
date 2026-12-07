"""No Track M input uses data after t, except the planned water volume (R-09)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.trackm import WEATHER_COLS, build_features

INPUTS_PAST_ONLY = ["soil_moisture", "ec", "ph", *WEATHER_COLS, "quarter", "day_period", "water_vol_past_4h"]


def _features(grid: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    return build_features(grid, grid["soil_moisture"], 1, cfg)


def test_inputs_unchanged_when_future_changes(synthetic_grid: pd.DataFrame, cfg: dict) -> None:
    base = _features(synthetic_grid, cfg)
    rng = np.random.default_rng(1)
    for pos in rng.integers(200, len(synthetic_grid) - 200, size=10):
        t = synthetic_grid.index[pos]
        g2 = synthetic_grid.copy()
        after = g2.index > t
        for c in [*WEATHER_COLS, "ec", "ph", "soil_moisture"]:
            g2.loc[after, c] = g2.loc[after, c] + 50.0
        g2.loc[after, "irrigation_duration_minutes"] = 10.0 - g2.loc[after, "irrigation_duration_minutes"]
        f2 = _features(g2, cfg)
        a, b = base.loc[t, INPUTS_PAST_ONLY], f2.loc[t, INPUTS_PAST_ONLY]
        assert np.allclose(a.to_numpy(float), b.to_numpy(float), equal_nan=True), f"future leak at {t}"
        # the decision variable is the planned future water: it must react
        assert base.loc[t, "water_vol_to_24h"] != f2.loc[t, "water_vol_to_24h"]


def test_weather_is_lagged_one_hour(synthetic_grid: pd.DataFrame, cfg: dict) -> None:
    f = _features(synthetic_grid, cfg)
    lag = cfg["weather_lag_minutes"] // cfg["sampling_minutes"]
    t = synthetic_grid.index[300]
    assert f.loc[t, "weather_temp"] == synthetic_grid["weather_temp"].iloc[300 - lag]


def test_water_windows(synthetic_grid: pd.DataFrame, cfg: dict) -> None:
    f = _features(synthetic_grid, cfg)
    litres = synthetic_grid["irrigation_duration_minutes"] * cfg["flow_rate"][1]
    i = 400
    t = synthetic_grid.index[i]
    assert np.isclose(f.loc[t, "water_vol_past_4h"], litres.iloc[i - 23:i + 1].sum())
    assert np.isclose(f.loc[t, "water_vol_to_24h"], litres.iloc[i + 1:i + 145].sum())


def test_error_codes_become_missing(synthetic_grid: pd.DataFrame, cfg: dict) -> None:
    g = synthetic_grid.copy()
    g.iloc[50, g.columns.get_loc("ec")] = -32256.0
    g.iloc[51, g.columns.get_loc("ph")] = 76.75
    f = _features(g, cfg)
    assert np.isnan(f["ec"].iloc[50]) and np.isnan(f["ph"].iloc[51])
