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
