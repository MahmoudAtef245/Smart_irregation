"""Phase 7 tuning: ``tune7`` = ``phase4.tune``; per-trial recording changes nothing; the 3c trial choice."""
from __future__ import annotations

import numpy as np
import pytest

from src.models import phase4, phase7
from src.utils import load_config, set_seeds

CFG = load_config("configs/phase7.yaml")


def _run(spec: dict, s: int, fs: str, trials: int, record: bool):
    set_seeds(42)
    d = phase7.get_data(CFG, s, fs)
    tr, te = phase4.outer_folds(CFG, d, 42, False)[0]
    best, recs, _ = phase7.tune7(CFG, spec, d, tr, s, 42, trials, record=record)
    pred = phase7.fit_predict7(CFG, spec, best, d, tr, te, 42, s)
    return best, recs, pred


@pytest.mark.parametrize("algo,fs,trials", [("et", "F1", 3), ("xgb_mono", "F0", 12)])
def test_tune7_equals_phase4_tune(algo: str, fs: str, trials: int) -> None:
    """Same best parameters and same refit predictions as the Phase 4 tuning loop. 12 XGB trials go past
    TPE's 10 random start-up trials, so the model-based part of the sampler is covered too."""
    s = 3
    set_seeds(42)
    d = phase7.get_data(CFG, s, fs)
    tr, te = phase4.outer_folds(CFG, d, 42, False)[0]
    p4, n4, _ = phase4.tune(CFG, algo, "level", d, tr, s, 42, trials, None, False, None)
    pred4 = phase4.fit_predict(phase4.make_candidate(CFG, algo, "level", p4, d["feats"], 42, s), d, tr, te)
    best, recs, pred = _run({"algo": algo, "target": "level", "fs": fs, "weighted": False}, s, fs, trials, True)
    assert best == p4 and len(recs) == n4 == trials
    assert np.array_equal(pred, np.asarray(pred4, float))


@pytest.mark.parametrize("spec,fs,trials", [
    ({"algo": "xgb_mono", "target": "level", "fs": "F0", "weighted": False}, "F0", 12),
    ({"algo": "et_mono", "target": "level", "fs": "F1", "weighted": True}, "F1", 3),
])
def test_recording_changes_nothing(spec: dict, fs: str, trials: int) -> None:
    """With and without the per-trial records: identical trial sequence (parameters and objective values),
    identical chosen trial, identical refit predictions."""
    b1, r1, p1 = _run(spec, 3, fs, trials, record=True)
    b0, r0, p0 = _run(spec, 3, fs, trials, record=False)
    assert [t["params"] for t in r1] == [t["params"] for t in r0]
    assert [t["value"] for t in r1] == [t["value"] for t in r0]
    assert b1 == b0 and np.array_equal(p1, p0)
    for t in r1:                                            # what 3c needs is there for every trial
        ua = t["user_attrs"]
        assert len(ua["inner_mae_folds"]) == len(ua["inner_f1_folds"]) == 3
        assert t["value"] == float(np.mean(ua["inner_mae_folds"]))
        assert ua["inner_f1"] == float(np.mean(ua["inner_f1_folds"])) and 0.0 <= ua["inner_f1"] <= 1.0
    assert all("user_attrs" not in t for t in r0)


def _t(n: int, mae: float, f1: float, state: str = "COMPLETE") -> dict:
    return {"number": n, "state": state, "value": mae, "params": {"x": n}, "user_attrs": {"inner_f1": f1}}


def test_select_f1_aware_rule() -> None:
    tr = [_t(0, 1.00, 0.70), _t(1, 1.04, 0.80), _t(2, 1.06, 0.99), _t(3, 1.02, 0.80), _t(4, float("inf"), 1.0)]
    assert phase7.select_f1_aware(tr, 0.05)["number"] == 3        # within 5 %, best F1, tie -> lower MAE
    assert phase7.select_f1_aware(tr, 0.0)["number"] == 0         # tol 0 -> the MAE choice
    tie = [_t(5, 1.0, 0.9), _t(2, 1.0, 0.9)]
    assert phase7.select_f1_aware(tie, 0.05)["number"] == 2       # full tie -> lower trial number
    with pytest.raises(ValueError):
        phase7.select_f1_aware([_t(0, 1.0, 0.5, "FAIL")], 0.05)


def test_f1sel_task_uses_only_trial_records() -> None:
    """The 3c task gets the base task's trial records and nothing from the outer test fold; its choice is the
    select_f1_aware choice and its refit equals a direct refit of those parameters."""
    spec = {"algo": "xgb_mono", "target": "level", "fs": "F0", "weighted": False}
    best, recs, _ = _run(spec, 3, "F0", 12, True)
    cfg = CFG | {"phase7": CFG["phase7"] | {"configs": CFG["phase7"]["configs"] | {
        "X": {"kind": "tune"} | spec, "X-f1sel": {"kind": "f1sel", "base": "X"}}}}
    r = phase7.run_task7(cfg, "X-f1sel", 3, 42, 0, 0, "test", base_trials=recs)
    pick = phase7.select_f1_aware(recs, CFG["phase7"]["f1sel_tol"])
    assert r["f1sel_trial"] == pick["number"] and r["params_raw"] == pick["params"]
    d = phase7.get_data(CFG, 3, "F0")
    tr, te = phase4.outer_folds(CFG, d, 42, False)[0]
    assert np.array_equal(np.asarray(r["p"]), phase7.fit_predict7(CFG, spec, pick["params"], d, tr, te, 42, 3))
    assert r["mae_choice_trial"] == min(recs, key=lambda t: (t["value"], t["number"]))["number"]
