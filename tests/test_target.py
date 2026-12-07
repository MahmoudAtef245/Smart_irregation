"""The Track M 24-h target: target time - t = 24 h within +/- one interval; nothing imputed."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features.trackm import build_target


def test_target_time_within_tolerance(synthetic_grid: pd.DataFrame) -> None:
    m = synthetic_grid["soil_moisture"]
    t = build_target(m, horizon_steps=144, tol_steps=1)
    has = t["target_24h"].notna()
    dt = t.loc[has, "target_ts"] - t.index[has]
    assert has.sum() > 0
    assert (dt >= pd.Timedelta(hours=24) - pd.Timedelta(minutes=10)).all()
    assert (dt <= pd.Timedelta(hours=24) + pd.Timedelta(minutes=10)).all()


def test_target_is_an_observation_never_imputed(synthetic_grid: pd.DataFrame) -> None:
    m = synthetic_grid["soil_moisture"]
    t = build_target(m, 144, 1)
    has = t["target_24h"].notna()
    looked_up = m.reindex(t.loc[has, "target_ts"]).to_numpy()
    assert np.allclose(looked_up, t.loc[has, "target_24h"].to_numpy())


def test_exact_bin_preferred_and_missing_dropped() -> None:
    idx = pd.date_range("2025-06-01", periods=3 * 144, freq="10min")
    m = pd.Series(np.nan, index=idx)
    m.iloc[0] = 1.0
    m.iloc[143] = 2.0      # 23 h 50 min after row 0
    m.iloc[144] = 3.0      # exactly 24 h
    m.iloc[145] = 4.0      # 24 h 10 min
    m.iloc[10] = 5.0       # row 10: bins 153..155 empty -> no target
    t = build_target(m, 144, 1)
    assert t["target_24h"].iloc[0] == 3.0
    assert t["target_ts"].iloc[0] == idx[144]
    assert np.isnan(t["target_24h"].iloc[10])


def test_saved_trackm_targets(cfg: dict) -> None:
    from src.data.split import load_trackm
    p = cfg["paths"]["processed_dir"] / "trackM_sector1.csv"
    if not p.exists():
        pytest.skip("Track M not built")
    for s in cfg["sectors"]:
        d = load_trackm(cfg, s)
        dt = d["target_ts"] - d["ts"]
        assert dt.between(pd.Timedelta(hours=24) - pd.Timedelta(minutes=10),
                          pd.Timedelta(hours=24) + pd.Timedelta(minutes=10)).all()
        assert d["target_24h"].notna().all() and d["soil_moisture"].notna().all()
