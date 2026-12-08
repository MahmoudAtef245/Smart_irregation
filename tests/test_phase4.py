"""Phase 4 safeguards: identical outer folds to Phase 1 L0/L1 (paired comparison), past-only Track R F1 features,
inner folds inside the outer training rows (R-43)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.data.load import load_published
from src.features.engineered import ENG_FEATURES
from src.models import phase4
from src.utils import load_config

CFG = load_config("configs/phase4.yaml")


def test_outer_folds_match_phase1() -> None:
    """Row counts and time ranges of every outer fold equal the saved Phase 1 L0 and L1 folds."""
    ref = pd.read_csv(CFG["paths"]["splits_dir"] / "ladder_cv_folds.csv", parse_dates=["test_from", "test_to"])
    for level, purge in (("L0", False), ("L1", True)):
        for s in (3, 5):
            data = phase4.track_r_data(CFG, s, "F0")
            for seed in (42, 46):
                r = ref[(ref.level == level) & (ref.sector == s) & (ref.seed == seed)].sort_values("fold")
                for (tr, te), row in zip(phase4.outer_folds(CFG, data, seed, purge), r.itertuples()):
                    assert len(tr) == row.train_rows and len(te) == row.test_rows
                    assert data["ts"].iloc[te].min() == row.test_from and data["ts"].iloc[te].max() == row.test_to


def test_track_r_f1_past_only() -> None:
    """Changing every published value after a cut time leaves the F1 features of earlier rows unchanged."""
    s = 3
    d = load_published(CFG, s)
    cut = d["ts"].iloc[len(d) // 2]
    base = phase4.track_r_engineered(CFG, s, d)
    d2 = d.copy()
    late = d2["ts"] > cut
    for c in ("soil_moisture", "weather_temp", "weather_radiation", "weather_rain", "irrigation_duration_minutes"):
        d2.loc[late, c] = d2.loc[late, c] * 3 + 7
    alt = phase4.track_r_engineered(CFG, s, d2)
    early = (~late).to_numpy()
    pd.testing.assert_frame_equal(base.loc[early, ENG_FEATURES], alt.loc[early, ENG_FEATURES])


def test_inner_folds_inside_outer_training() -> None:
    data = phase4.track_r_data(CFG, 3, "F0")
    tr, te = phase4.outer_folds(CFG, data, 42, False)[0]
    for itr, iva in phase4.inner_folds(CFG, data, tr, 42, purge=True):
        assert set(itr) <= set(tr) and set(iva) <= set(tr)
        assert not set(itr) & set(iva)
        assert not set(iva) & set(te)


def _tmp_cfg(tmp_path) -> dict:
    import copy
    c = copy.deepcopy(CFG)
    c["paths"] = dict(c["paths"]) | {"interim_dir": tmp_path, "results_csv": tmp_path / "results.csv"}
    c["n_jobs"] = 2
    return c


def test_run_tasks_resume_and_append(tmp_path) -> None:
    """R-49: each finished task is appended at once; a rerun skips it; a truncated last line is ignored."""
    cfg = _tmp_cfg(tmp_path)
    tasks = [{"level": "screen", "algo": a, "target": "level", "fs": "F0", "s": 3, "seed": 42, "fold": 0,
              "trials": 1, "timeout": 30} for a in ("linear", phase4.PERSIST)]
    phase4.run_tasks(cfg, "screen", tasks)
    f = phase4.stage_dir(cfg, "screen") / "tasks.jsonl"
    assert len(f.read_text(encoding="utf-8").splitlines()) == 2
    assert not (phase4.stage_dir(cfg, "screen") / "RUNNING.lock").exists()
    with f.open("a", encoding="utf-8") as fh:
        fh.write('{"key": "broken')                                    # simulated kill mid-write
    phase4.run_tasks(cfg, "screen", tasks)                             # nothing to run
    lines = f.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3 and len(phase4.read_tasks(cfg, "screen")) == 2
    assert (phase4.stage_dir(cfg, "screen") / "pred" / f"{phase4.task_key(tasks[0])}.npz").exists()


def test_screen_task_list() -> None:
    """66 configurations + 2 references, x 5 sectors x 5 outer folds, seed 42 only; keys unique."""
    t = phase4.stage_tasks(CFG, "screen")
    assert len(t) == (66 + 2) * 5 * 5
    assert len({phase4.task_key(x) for x in t}) == len(t)
    assert {x["seed"] for x in t} == {42}


def test_trial_cap_hit_logged_and_rerun_supersedes(tmp_path) -> None:
    """R-50 / D-47: a trial longer than the per-trial cap stops the study and is logged as a cap hit;
    the uncapped re-run (rerun = 1) supersedes the capped record."""
    cfg = _tmp_cfg(tmp_path)
    t = {"level": "L0", "algo": "ridge", "target": "level", "fs": "F0", "s": 3, "seed": 42, "fold": 0,
         "trials": 3, "timeout": None, "trial_cap": 1e-9}
    phase4.run_tasks(cfg, "L0", [t])
    first = phase4.read_tasks(cfg, "L0").iloc[0]
    assert first["n_trials"] == 1 and first["trials_designed"] == 3
    assert (phase4.stage_dir(cfg, "L0") / "cap_hits.jsonl").exists()
    phase4.run_tasks(cfg, "L0", [t | {"trial_cap": None, "rerun": 1}])
    again = phase4.read_tasks(cfg, "L0")
    assert len(again) == 1 and again.iloc[0]["n_trials"] == 3 and again.iloc[0]["rerun"] == 1


def test_r51_final_rank_and_step3() -> None:
    """R-51 / D-48: L0-final ranking = mean over sectors of the per-sector seed mean (ties by screen rank);
    incomplete L0 refuses; step 3 = the L0-final top 2 without the configuration run in L1 at step 1."""
    fin = [("et", "level", "F1"), ("rf", "level", "F1"), ("xgb", "level", "F1")]
    mae = {"et": 2.0, "rf": 1.0, "xgb": 1.0}            # rf and xgb tie -> rf first (better screen rank)
    rows = [{"algo": a, "target": "level", "fs": "F1", "sector": s, "seed": seed,
             "MAE": mae[a] + (0.5 if s == 1 else 0.0) * (seed - 42)}
            for a in mae for s in (1, 2) for seed in (42, 43)]
    u = pd.DataFrame(rows)
    r = phase4.rank_final_units(u, fin, n_units=4)
    assert list(r["algo"]) == ["rf", "xgb", "et"] and list(r["rank_L0"]) == [1, 2, 3]
    assert np.isclose(r.loc[r["algo"] == "et", "mean_sector_MAE_L0"].iloc[0], (2.25 + 2.0) / 2)
    try:
        phase4.rank_final_units(u.iloc[1:], fin, n_units=4)
        raise AssertionError("incomplete L0 must refuse")
    except SystemExit:
        pass
    ranked = [(x.algo, x.target, x.fs) for x in r.itertuples()]
    first = ("et", "level", "F1")
    assert phase4.step3_configs(ranked, first, 2) == [("rf", "level", "F1"), ("xgb", "level", "F1")]  # ET not in top 2
    assert phase4.step3_configs([first] + ranked[:1], first, 2) == [("rf", "level", "F1")]          # usual case
    assert phase4.step3_configs([ranked[0], first], first, 2) == [("rf", "level", "F1")]


def test_r51_step1_tasks() -> None:
    """Step 1 = ET-level-F1 + the reproduction, 5 sectors x 5 seeds x 5 folds, 30 trials, safety cap, L1."""
    t = phase4.stage_tasks(CFG, "robust_first")
    assert len(t) == 2 * 5 * 5 * 5 and {x["level"] for x in t} == {"L1"}
    assert {(x["algo"], x["target"], x["fs"]) for x in t} == {("et", "level", "F1"), (phase4.REPRO, "level", "F0")}
    et = [x for x in t if x["algo"] == "et"]
    assert all(x["trials"] == CFG["phase4"]["final_trials"] and x["timeout"] is None
               and x["trial_cap"] == CFG["phase4"]["final_safety_cap_s"] for x in et)
    assert len(phase4.stage_tasks(CFG, "final")) == 7 * 5 * 5 * 5
