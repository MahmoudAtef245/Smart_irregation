"""Phase 3 safeguards: the one-run guard (R-32) and the 24-h moving time blocks of the bootstrap (D-31, D-34)."""
from __future__ import annotations

import copy

import numpy as np
import pandas as pd
import pytest

from src.evaluation.phase3_analysis import block_indices
from src.models import phase3
from src.utils import load_config


def test_guard_refuses_second_run(tmp_path) -> None:
    """With a 'phase3' row already in a (temporary copy of the) test log, the run exits before loading data."""
    cfg = copy.deepcopy(load_config("configs/phase3.yaml"))
    log = tmp_path / "test_log.csv"
    pd.DataFrame([{"phase_tag": "phase3", "model": "x"}]).to_csv(log, index=False)
    cfg["paths"] = dict(cfg["paths"]) | {"test_log_csv": log, "processed_dir": tmp_path, "models_dir": tmp_path}
    with pytest.raises(SystemExit, match="Refusing"):
        phase3.run(cfg, rehearsal=False)
    assert not (tmp_path / "phase3_test_predictions.csv").exists()


def test_time_blocks() -> None:
    rng = np.random.default_rng(0)
    # irregular sampling: gaps of 10 min to 12 h
    ts = pd.Timestamp("2025-06-01") + pd.to_timedelta(np.cumsum(rng.choice([10, 10, 60, 720], size=150)), unit="min")
    t = ts.to_numpy()
    idx = block_indices(t, 24.0, 50, np.random.default_rng(1))
    assert idx.shape == (50, len(t))
    assert idx.min() >= 0 and idx.max() < len(t)
    # rows inside one block are consecutive and lie within 24 h of the block start
    row = idx[0]
    starts = np.r_[0, np.where(np.diff(row) != 1)[0] + 1]
    for a, b in zip(starts, np.r_[starts[1:], len(row)]):
        blk = row[a:b]
        assert (t[blk[-1]] - t[blk[0]]) < np.timedelta64(24, "h") or b == len(row)
    # resamples differ (variance is possible even when the series is shorter than 144 rows)
    assert len({tuple(r) for r in idx[:10]}) > 1


def test_refit_water_check_reads_no_test_rows() -> None:
    """R-39: the post-refit water check loads train / gap / validation rows only."""
    from src.data.load import feature_sets
    from src.evaluation.water_check_refit import NO_TEST
    from src.models.phase2 import assignments, sector_data
    cfg = load_config("configs/phase3.yaml")
    feats = feature_sets(cfg)["F0"]
    for s in cfg["sectors"]:
        d = sector_data(cfg, s, feats, assignments(cfg), keep=NO_TEST)["df"]
        assert not d["split"].isin(["test", "test_dry"]).any()


def test_pooled_rows_bootstrap_matches_point_estimate() -> None:
    """D-36: the pooled-row difference is the row-weighted mean and its CI is computed from the same draws."""
    from src.evaluation.phase3_analysis import compare
    rng = np.random.default_rng(0)
    rows = []
    for s, n in ((1, 30), (2, 300)):
        ts = pd.Timestamp("2025-06-01") + pd.to_timedelta(np.arange(n) * 10, unit="min")
        for mid, shift in (("X", 1.0), ("Y", 0.0)):
            rows.append(pd.DataFrame({"model_id": mid, "test_set": "test", "sector": s, "ts": ts,
                                      "ae": np.abs(rng.normal(size=n)) + shift * (s == 1)}))
    sm = pd.concat(rows)
    r = compare(sm, "X", "Y", "test", 24.0, 200, 42)
    x = sm[sm.model_id == "X"].ae.to_numpy()
    y = sm[sm.model_id == "Y"].ae.to_numpy()
    assert abs(r["pooled_rows_MAE_diff"] - (x.mean() - y.mean())) < 1e-12
    assert r["pooled_rows_ci95_lo"] <= r["pooled_rows_ci95_hi"]
    assert abs(r["pooled_rows_MAE_diff"]) < abs(r["MAE_diff"])      # sector 1 (shifted) is small: less weight
