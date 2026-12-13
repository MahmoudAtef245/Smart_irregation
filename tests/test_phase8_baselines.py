"""Phase 8 step 8.1 baselines (reports/PHASE8_PLAN.md): folds, persistence, Ridge wrapper, purge, alpha grid."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.models import phase4
from src.models.phase7 import get_data, read_records, strict_purge
from src.models.phase8_baselines import (RidgeBaseline, alpha_grid, check_fold, persistence, pick_alpha,
                                         ridge_folds, run_task8, run_tasks)
from src.utils import PROJECT_ROOT, load_config


@pytest.fixture(scope="module")
def cfg() -> dict:
    return load_config("configs/phase8.yaml")


def test_alpha_grid_and_tie_rule(cfg):
    g = alpha_grid(cfg)
    assert len(g) == 13
    assert g[0] == pytest.approx(1e-3) and g[-1] == pytest.approx(1e3)
    assert np.allclose(np.diff(np.log10(g)), 0.5)
    assert pick_alpha({0.1: 1.0, 1.0: 0.5, 10.0: 0.5}) == 10.0       # tie -> the larger alpha
    assert pick_alpha({0.1: 0.4, 1.0: 0.5}) == 0.1
    ext = alpha_grid(cfg, "ext")                                     # P8-D18
    assert len(ext) == 17 and ext[-1] == pytest.approx(1e5) and np.allclose(ext[:13], g)


def test_task_counts(cfg):
    assert len(run_tasks(cfg, "persist")) == 2 * 5 * 10 * 5
    assert len(run_tasks(cfg, "ridge")) == 2 * 5 * 5 * 5
    pg = run_tasks(cfg, "ridge_pg")
    assert len(pg) == 2 * 4 * 5 * 5 and {t["s"] for t in pg} == {1, 2, 4, 5}
    assert len(run_tasks(cfg, "ridge_ext")) == 250 and len(run_tasks(cfg, "ridge_ext_pg")) == 200


def test_persistence_uses_row_t_only():
    df = pd.DataFrame({"soil_moisture": [10.0, 11.0, 12.0, 13.0], "sm_mean_24h": [np.nan, 10.5, 11.0, 11.5]})
    te = np.array([1, 3])
    p, n = persistence(df, te, "soil_moisture", None)
    assert np.array_equal(p, [11.0, 13.0]) and n == 0
    df2 = df.copy()
    df2.loc[[0, 2], "soil_moisture"] = [-99.0, 99.0]                  # other rows changed: same predictions
    assert np.array_equal(persistence(df2, te, "soil_moisture", None)[0], p)
    p24, n24 = persistence(df, np.array([0, 2]), "sm_mean_24h", "soil_moisture")
    assert np.array_equal(p24, [10.0, 11.0]) and n24 == 1              # row 0 falls back to soil_moisture
    with pytest.raises(ValueError):
        persistence(df, np.array([0]), "sm_mean_24h", None)


def _toy(n: int = 60, seed: int = 0) -> tuple[pd.DataFrame, np.ndarray]:
    r = np.random.default_rng(seed)
    X = pd.DataFrame({"a": r.normal(size=n), "b": r.normal(5, 2, size=n),
                      "quarter": r.integers(1, 3, size=n), "day_period": r.integers(0, 4, size=n)})
    X.loc[::7, "b"] = np.nan
    y = 2 * X["a"].to_numpy() + np.nan_to_num(X["b"].to_numpy()) + X["quarter"].to_numpy()
    return X, y


def test_ridge_fits_on_training_rows_only():
    X, y = _toy()
    tr, te = np.arange(40), np.arange(40, 60)
    m1 = RidgeBaseline(list(X.columns), ["quarter", "day_period"], 1.0).fit(X.iloc[tr], y[tr])
    X2 = X.copy()
    X2.loc[te, "b"] = 1e6                                             # test rows changed
    m2 = RidgeBaseline(list(X.columns), ["quarter", "day_period"], 1.0).fit(X2.iloc[tr], y[tr])
    assert np.allclose(m1.model.named_steps["ridge"].coef_, m2.model.named_steps["ridge"].coef_)
    imp = m1.model.named_steps["pre"].named_transformers_["num"].named_steps["impute"]
    assert imp.statistics_[1] == pytest.approx(np.nanmedian(X["b"].iloc[tr]))   # training median
    sc = m1.model.named_steps["pre"].named_transformers_["num"].named_steps["scale"]
    assert sc.mean_[0] == pytest.approx(X["a"].iloc[tr].mean())


def test_one_hot_unseen_category_and_missing_category():
    X, y = _toy()
    m = RidgeBaseline(list(X.columns), ["quarter", "day_period"], 1.0).fit(X.iloc[:40], y[:40])
    enc = m.model.named_steps["pre"].named_transformers_["cat"]
    assert [list(c) for c in enc.categories_] == [sorted(X["quarter"].iloc[:40].unique()),
                                                 sorted(X["day_period"].iloc[:40].unique())]
    Xn = X.iloc[40:].copy()
    Xn["quarter"] = 4                                                 # never seen in training
    assert np.all(np.isfinite(m.predict(Xn)))
    assert np.all(enc.transform(Xn[["quarter", "day_period"]])[:, :len(enc.categories_[0])] == 0)
    Xb = X.copy().astype({"quarter": float})
    Xb.loc[3, "quarter"] = np.nan
    with pytest.raises(ValueError):
        RidgeBaseline(list(X.columns), ["quarter", "day_period"], 1.0).fit(Xb, y)


def test_purge_outer_and_inner(cfg):
    data = get_data(cfg, 1, "F0")
    tr, te = phase4.outer_folds(cfg, data, 42, False)[0]
    h, n = cfg["phase7"]["purge_rows"], len(data["y"])
    trp, inner, n_before = ridge_folds(cfg, data, tr, te, 42, True)
    assert n_before == len(tr) and np.array_equal(trp, strict_purge(tr, te, n, h))
    for itr, iva in inner:
        assert set(itr) <= set(trp)
        assert np.array_equal(itr, strict_purge(itr, iva, n, h))      # nothing left to purge
        d = np.abs(itr[:, None] - np.sort(iva)[None, :]).min(axis=1)
        assert d.min() >= 1
    tr0, inner0, _ = ridge_folds(cfg, data, tr, te, 42, False)
    assert np.array_equal(tr0, tr)
    assert [len(a) for a, _ in inner0] == [len(a) for a, _ in phase4.inner_folds(cfg, data, tr, 42, False)]


def test_baseline_folds_equal_phase7_record(cfg):
    """P8-D02 on one real task: the Persist-Last test rows of S3, seed 47, fold 0 equal the step 7.5 A record."""
    recs, _ = read_records(PROJECT_ROOT / cfg["phase7"]["out_dir"] / cfg["phase7"]["record_files"]["s75"])
    ref = {(r["sector"], r["seed"], r["fold"]): np.asarray(r["te"], dtype=int) for r in recs if r["config"] == "A"}
    rec = run_task8(cfg, "Persist-Last", 3, 47, 0, env={})
    check_fold(rec, ref)
    assert rec["MAE"] == pytest.approx(np.mean(np.abs(np.asarray(rec["p"]) - get_data(cfg, 3, "F1")["y"][rec["te"]])))
    bad = dict(rec, te=rec["te"][1:])
    with pytest.raises(SystemExit):
        check_fold(bad, ref)
