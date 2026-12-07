"""F1 engineered features use bins <= t only (D-20), and the Phase-2 inner folds respect the 24-h gap."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features.engineered import ENG_FEATURES, build_engineered
from src.features.trackm import WEATHER_COLS
from src.utils import load_config


@pytest.fixture(scope="module")
def cfg2() -> dict:
    return load_config("configs/phase2.yaml")


def test_engineered_no_future(synthetic_grid: pd.DataFrame, cfg2: dict) -> None:
    g = synthetic_grid
    base = build_engineered(g, g["soil_moisture"], 1, cfg2)
    rng = np.random.default_rng(3)
    for pos in rng.integers(200, len(g) - 50, size=10):
        t = g.index[pos]
        g2 = g.copy()
        after = g2.index > t
        for c in [*WEATHER_COLS, "soil_moisture"]:
            g2.loc[after, c] = g2.loc[after, c] + 50.0
        g2.loc[after, "irrigation_duration_minutes"] = 10.0 - g2.loc[after, "irrigation_duration_minutes"]
        f2 = build_engineered(g2, g2["soil_moisture"], 1, cfg2)
        assert np.allclose(base.loc[t].to_numpy(float), f2.loc[t].to_numpy(float), equal_nan=True), f"leak at {t}"


def test_engineered_values(synthetic_grid: pd.DataFrame, cfg2: dict) -> None:
    g = synthetic_grid
    f = build_engineered(g, g["soil_moisture"], 1, cfg2)
    assert list(f.columns) == ENG_FEATURES
    i = 500
    litres = g["irrigation_duration_minutes"] * cfg2["flow_rate"][1]
    assert np.isclose(f["water_vol_past_24h"].iloc[i], litres.iloc[i - 143:i + 1].sum())
    m = g["soil_moisture"]
    if not np.isnan(m.iloc[i]) and not np.isnan(f["sm_lag_1h"].iloc[i]):
        assert np.isclose(f["sm_diff_1h"].iloc[i], m.iloc[i] - f["sm_lag_1h"].iloc[i])
    last = m.iloc[: i - 6 + 1].dropna()
    if len(last) and (g.index[i - 6] - last.index[-1]) <= pd.Timedelta(hours=2):
        assert np.isclose(f["sm_lag_1h"].iloc[i], last.iloc[-1])


def test_inner_folds_gap() -> None:
    from src.models.phase2 import inner_folds
    ts = pd.Series(pd.date_range("2025-03-01", periods=2000, freq="30min"))
    tts = ts + pd.Timedelta(hours=24)
    folds = inner_folds(ts, tts, np.arange(2000), 4, pd.Timedelta(hours=24))
    assert len(folds) == 3
    for tr, va in folds:
        assert ts.iloc[tr].max() + pd.Timedelta(hours=24) <= ts.iloc[va].min()
        assert tts.iloc[tr].max() < ts.iloc[va].min()


def test_phase2_never_loads_test(cfg2: dict) -> None:
    from src.models.phase2 import assignments, sector_data
    from src.data.load import feature_sets
    p = cfg2["paths"]["splits_dir"] / "trackM_split_assignments.csv"
    if not p.exists():
        pytest.skip("split not created")
    asg = assignments(cfg2)
    d = sector_data(cfg2, 4, feature_sets(cfg2)["F0"], asg)
    assert set(d["df"]["split"]) <= {"train", "gap", "val"}
