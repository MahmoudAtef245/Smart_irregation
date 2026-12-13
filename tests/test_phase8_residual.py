"""Phase 8 step 8.1b (P8-D19, exploratory): residual ET-Eng-M (``E-res``)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.models.phase7 import MonoETCandidate, get_data, make_model, spec_of
from src.models.phase8_baselines import persistence
from src.models.phase8_residual import ResMonoETCandidate, offset
from src.models.zoo import SM, W
from src.utils import PROJECT_ROOT, load_config

PARAMS = {"n_estimators": 30, "max_depth": 8, "min_samples_leaf": 3, "max_features": 0.8}


@pytest.fixture(scope="module")
def cfg():
    return load_config("configs/phase7.yaml")


def test_configs_and_record_file(cfg):
    for cid, purge in (("E-res", None), ("E-res-pg", "strict")):
        sp = spec_of(cfg, cid)
        assert (sp["algo"], sp["target"], sp["fs"], sp["weighted"], sp.get("purge")) == \
            ("et_mono", "res24", "F1", False, purge)
    e = spec_of(cfg, "E")
    assert (e["algo"], e["fs"], e["weighted"]) == ("et_mono", "F1", False)       # the same model as E otherwise
    f = (PROJECT_ROOT / cfg["phase7"]["out_dir"] / cfg["phase7"]["record_files"]["res"]).resolve()
    assert f == (PROJECT_ROOT / "data" / "interim" / "phase8" / "res" / "L0" / "tasks.jsonl").resolve()


def test_rl_configs_reuse_delta_target(cfg):
    """Arm RL (P8-D23) = E with the existing Phase 4 delta target: MonoETCandidate, no new code."""
    for cid, purge in (("E-RL", None), ("E-RL-pg", "strict")):
        sp = spec_of(cfg, cid)
        assert (sp["algo"], sp["target"], sp["fs"], sp["weighted"], sp.get("purge")) == \
            ("et_mono", "delta", "F1", False, purge)
    d = get_data(cfg, 3, "F1")
    c = make_model(cfg, spec_of(cfg, "E-RL"), PARAMS, d["feats"], 42, 3)
    assert type(c) is MonoETCandidate
    tr, te = np.arange(0, 800), np.arange(800, len(d["y"]))
    c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])
    Xte = d["Xraw"].iloc[te]
    np.testing.assert_allclose(c.predict(Xte, d["Xff"].iloc[te]),
                               Xte[SM].to_numpy(float) + c.model.predict(Xte[c.features]))


def test_make_model_dispatch(cfg):
    d = get_data(cfg, 3, "F1")
    assert type(make_model(cfg, spec_of(cfg, "E-res"), PARAMS, d["feats"], 42, 3)) is ResMonoETCandidate
    assert type(make_model(cfg, spec_of(cfg, "E"), PARAMS, d["feats"], 42, 3)) is MonoETCandidate   # E unchanged


def test_offset_is_persist_24h(cfg):
    """o(t) equals the step 8.1 Persist-24h prediction row by row (same source and fallback)."""
    for s in (1, 3):
        d = get_data(cfg, s, "F1")
        rows = np.arange(len(d["y"]))
        p, nfb = persistence(d["df"], rows, "sm_mean_24h", "soil_moisture")
        assert nfb > 0                                     # the fallback is exercised
        np.testing.assert_array_equal(offset(d["Xraw"]), p)


def test_offset_fallback_and_errors():
    X = pd.DataFrame({"sm_mean_24h": [30.0, np.nan, 32.0], SM: [29.0, 31.0, np.nan]})
    np.testing.assert_array_equal(offset(X), [30.0, 31.0, 32.0])
    with pytest.raises(ValueError):
        offset(pd.DataFrame({"sm_mean_24h": [np.nan], SM: [np.nan]}))
    with pytest.raises(ValueError):
        offset(pd.DataFrame({SM: [30.0]}))                 # F0 has no sm_mean_24h


def test_residual_fit_and_prediction(cfg):
    """The tree is fitted on y - o(t); the prediction is o(t) + the tree's output."""
    d = get_data(cfg, 3, "F1")
    tr, te = np.arange(0, 800), np.arange(800, len(d["y"]))
    c = make_model(cfg, spec_of(cfg, "E-res"), PARAMS, d["feats"], 42, 3)
    c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])
    Xte = d["Xraw"].iloc[te]
    tree = c.model.predict(Xte[c.features])
    np.testing.assert_allclose(c.predict(Xte, d["Xff"].iloc[te]), offset(Xte) + tree)
    # the training residuals are centred near zero, unlike the level target
    assert abs(np.mean(c.model.predict(d["Xraw"].iloc[tr][c.features]))) < abs(np.mean(d["y"][tr])) / 10
    with pytest.raises(ValueError):
        ResMonoETCandidate("et_mono", "level", PARAMS, d["feats"], seed=42).fit(
            d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])


@pytest.mark.parametrize("cid", ["E-res", "E-RL"])
@pytest.mark.parametrize("s", [3, 4])
def test_final_prediction_monotone_in_water(cfg, s, cid):
    """P8-D19 / P8-D23: the FINAL prediction (offset + tree) is non-decreasing in water_vol_to_24h, row by row,
    for arm R24 (offset sm_mean_24h) and arm RL (offset soil_moisture)."""
    d = get_data(cfg, s, "F1")
    n = len(d["y"])
    tr = np.arange(0, int(0.8 * n))
    te = np.arange(int(0.8 * n), n)[:400]
    c = make_model(cfg, spec_of(cfg, cid), PARAMS, d["feats"], 42, s)
    c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])
    Xr, Xf = d["Xraw"].iloc[te].copy(), d["Xff"].iloc[te].copy()
    prev = c.predict(Xr, Xf)
    for add in (2.0, 11.0, 33.0, 66.0, 132.0, 198.0):      # litres added to the planned water (10-180 min x 1.1 L/min)
        Xr2, Xf2 = Xr.copy(), Xf.copy()
        Xr2[W] = Xr[W] + add
        Xf2[W] = Xf[W] + add
        p = c.predict(Xr2, Xf2)
        assert np.all(p >= prev - 1e-12), f"S{s}: prediction fell when {add} L were added"
        prev = p
    # neither offset moves with water
    np.testing.assert_array_equal(offset(Xr2), offset(Xr))
    np.testing.assert_array_equal(Xr2[SM].to_numpy(float), Xr[SM].to_numpy(float))
