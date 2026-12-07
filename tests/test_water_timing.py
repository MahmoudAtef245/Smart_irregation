"""Stage C water-timing inputs (D-22): they partition water_vol_to_24h exactly and use only bins t+1..t+144."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.features.water_timing import HOURLY, W012, W1224, build_water_timing
from src.models.zoo import HOURLY as ZOO_HOURLY, Candidate, make_estimator


def _litres(n: int = 600, seed: int = 0) -> pd.Series:
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01", periods=n, freq="10min")
    return pd.Series(rng.choice([0.0, 0.0, 0.0, 11.0], size=n), index=idx)


def test_windows_and_hours_sum_to_total() -> None:
    lit = _litres()
    f = build_water_timing(lit, 144, 6)
    fwd = pd.api.indexers.FixedForwardWindowIndexer(window_size=144)
    total = lit.shift(-1).rolling(window=fwd, min_periods=144).sum()
    ok = total.notna()
    assert ok.sum() > 100
    assert np.allclose((f[W012] + f[W1224])[ok], total[ok])
    assert np.allclose(f[HOURLY].sum(axis=1)[ok], total[ok])
    assert f.loc[ok, HOURLY].notna().all().all()


def test_window_bins_exact() -> None:
    lit = _litres(seed=1)
    f = build_water_timing(lit, 144, 6)
    i = 100
    assert np.isclose(f[W012].iloc[i], lit.iloc[i + 1:i + 73].sum())
    assert np.isclose(f[W1224].iloc[i], lit.iloc[i + 73:i + 145].sum())
    for k in (0, 7, 23):
        assert np.isclose(f[HOURLY[k]].iloc[i], lit.iloc[i + 1 + 6 * k:i + 7 + 6 * k].sum())
    # water at bin t itself (already applied, before the decision) is not part of the plan
    lit2 = lit.copy()
    lit2.iloc[i] += 100.0
    assert np.isclose(build_water_timing(lit2, 144, 6)[W012].iloc[i], f[W012].iloc[i])


def test_monotone_on_both_windows() -> None:
    est = make_estimator("xgb_mono", {"n_estimators": 5}, ["soil_moisture", W012, W1224, "ec"], seed=0)
    assert tuple(est.get_params()["monotone_constraints"]) == (0, 1, 1, 0)


def test_hybrid_v2_weights_and_g_inputs() -> None:
    assert ZOO_HOURLY == HOURLY
    feats = ["soil_moisture", "ec", "water_vol_to_24h"] + HOURLY
    c = Candidate("hybrid_v2", "delta", {"a": 0.2, "g": "ridge", "alpha": 1.0}, feats, tau=2.0)
    assert c.g_features() == ["soil_moisture", "ec"]          # no planned water in g
    X = pd.DataFrame(0.0, index=[0], columns=feats)
    X[HOURLY[23]] = 10.0                                      # 10 L in the last hour: lag 0.5 h
    assert np.isclose(c.water_term(X)[0], 0.2 * 10.0 * np.exp(-0.5 / 2.0))
