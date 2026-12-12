"""Phase 7 wrappers: monotone Extra Trees (configuration E), sample weights (3b), class-weight rule.

The wrappers must equal the existing Phase 4 path when their new option is off, so a Phase 7 difference can
only come from the option itself.
"""
from __future__ import annotations

import numpy as np
import pytest
from sklearn.ensemble import ExtraTreesRegressor

from src.models import phase4, phase7
from src.models.zoo import W, Candidate
from src.utils import load_config

CFG = load_config("configs/phase7.yaml")
ET_P = {"n_estimators": 60, "max_depth": 10, "min_samples_leaf": 2, "max_features": 0.8}
XGB_P = {"n_estimators": 80, "max_depth": 4, "learning_rate": 0.1, "subsample": 0.8, "colsample_bytree": 0.8,
         "min_child_weight": 2.0, "reg_lambda": 1.0}


@pytest.fixture(scope="module")
def s3() -> dict:
    d = phase4.track_r_data(CFG, 3, "F1")
    tr, te = phase4.outer_folds(CFG, d, 42, False)[0]
    return {"d": d, "tr": tr, "te": te}


def _fit_pred(c, d, tr, te, **kw):
    c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr], **kw)
    return np.asarray(c.predict(d["Xraw"].iloc[te], d["Xff"].iloc[te]), float)


def test_monotonic_cst_et_fits_with_nan_synthetic() -> None:
    """Pinned scikit-learn: ExtraTreesRegressor(monotonic_cst) fits with NaN in other inputs; raising only the
    constrained input never lowers the prediction."""
    rng = np.random.default_rng(0)
    X = rng.normal(size=(600, 5))
    y = 2 * X[:, 0] - X[:, 1] + rng.normal(size=600)
    X[:, 1:][rng.random((600, 4)) < 0.15] = np.nan
    m = ExtraTreesRegressor(n_estimators=50, random_state=0, monotonic_cst=[1, 0, 0, 0, 0]).fit(X, y)
    for step in (0.01, 0.5, 3.0):
        X2 = X.copy()
        X2[:, 0] += step
        assert np.min(m.predict(X2) - m.predict(X)) >= 0.0


def test_mono_et_never_decreases_with_water_on_s3(s3: dict) -> None:
    """Configuration E on real S3 rows (F1 has NaN): +10 ... +180 min of water never lowers the prediction."""
    d, tr, te = s3["d"], s3["tr"], s3["te"]
    assert d["Xraw"].iloc[tr].isna().any().any()                 # the test really covers NaN inputs
    c = phase7.MonoETCandidate("et_mono", "level", ET_P, d["feats"], seed=42)
    p0 = _fit_pred(c, d, tr, te)
    for mins in (10, 30, 60, 120, 180):
        Xr, Xf = d["Xraw"].iloc[te].copy(), d["Xff"].iloc[te].copy()
        Xr[W] += mins * 1.1
        Xf[W] += mins * 1.1
        assert np.min(np.asarray(c.predict(Xr, Xf)) - p0) >= 0.0


def test_mono_et_without_constraint_equals_zoo_et(s3: dict) -> None:
    d, tr, te = s3["d"], s3["tr"], s3["te"]
    a = _fit_pred(Candidate("et", "level", ET_P, d["feats"], seed=42), d, tr, te)
    b = _fit_pred(phase7.MonoETCandidate("et_mono", "level", ET_P, d["feats"], seed=42, mono=False), d, tr, te)
    assert np.array_equal(a, b)


@pytest.mark.parametrize("algo,params", [("et", ET_P), ("xgb_mono", XGB_P)])
def test_weighted_wrapper_equals_candidate(s3: dict, algo: str, params: dict) -> None:
    """No weights -> bit-identical to zoo.Candidate; all weights = 1 -> the same predictions."""
    d, tr, te = s3["d"], s3["tr"], s3["te"]
    a = _fit_pred(Candidate(algo, "level", params, d["feats"], seed=42), d, tr, te)
    b = _fit_pred(phase7.WeightedCandidate(algo, "level", params, d["feats"], seed=42), d, tr, te)
    c = _fit_pred(phase7.WeightedCandidate(algo, "level", params, d["feats"], seed=42), d, tr, te,
                  sample_weight=np.ones(len(tr)))
    assert np.array_equal(a, b)
    np.testing.assert_allclose(a, c, rtol=0, atol=1e-6)


def test_make_model_unweighted_is_the_phase4_object() -> None:
    m = phase7.make_model(CFG, {"algo": "et", "target": "level", "weighted": False}, ET_P, ["a"], 42, 3)
    assert type(m) is Candidate


def test_class_weights_rule() -> None:
    y = np.array([0] * 90 + [1] * 9 + [2] * 1)
    w = phase7.class_weights(y, clip=10.0)
    raw = np.array([1 / 0.9] * 90 + [1 / 0.09] * 9 + [1 / 0.01])
    np.testing.assert_allclose(w, np.minimum(raw / raw.mean(), 10.0))
    assert w.max() <= 10.0
    np.testing.assert_allclose(phase7.class_weights(np.array([0, 0, 1, 1]), 10.0), 1.0)


def test_class_weights_use_training_rows_only(s3: dict) -> None:
    """Changing the classes of the predicted (validation / test) rows leaves a weighted fit unchanged."""
    d, tr, te = s3["d"], s3["tr"], s3["te"]
    spec = {"algo": "et", "target": "level", "fs": "F1", "weighted": True}
    a = phase7.fit_predict7(CFG, spec, ET_P, d, tr, te, 42, 3)
    d2 = dict(d)
    d2["ycls"] = d["ycls"].copy()
    d2["ycls"][te] = 4 - d2["ycls"][te]
    b = phase7.fit_predict7(CFG, spec, ET_P, d2, tr, te, 42, 3)
    assert np.array_equal(a, b)
    unweighted = phase7.fit_predict7(CFG, spec | {"weighted": False}, ET_P, d, tr, te, 42, 3)
    assert not np.array_equal(a, unweighted)                     # the weights do act
