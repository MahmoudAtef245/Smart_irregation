"""Split tests: no overlap, 24-h gaps honoured, dry-down after the season, pooled exclusion, purging."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from src.data.split import assign_option_c, pooled_exclusion, purge_train

GAP = pd.Timedelta(hours=24)


@pytest.fixture(scope="module")
def saved(cfg: dict) -> tuple[pd.DataFrame, dict]:
    p = cfg["paths"]["splits_dir"] / "trackM_split_assignments.csv"
    if not p.exists():
        pytest.skip("split not created")
    a = pd.read_csv(p, parse_dates=["ts", "target_ts"])
    meta = json.loads((cfg["paths"]["splits_dir"] / "trackM_split.json").read_text(encoding="utf-8"))
    return a, meta


def test_saved_split_order_and_gaps(saved: tuple[pd.DataFrame, dict], cfg: dict) -> None:
    a, meta = saved
    for s in cfg["sectors"]:
        d = a[a["sector"] == s]
        tr, va, te, dry = (d[d["split"] == k] for k in ("train", "val", "test", "test_dry"))
        assert len(tr) and len(va) and len(te)
        assert d["ts"].is_unique
        assert tr["ts"].max() + GAP <= va["ts"].min()
        assert va["ts"].max() + GAP <= te["ts"].min()
        assert tr["target_ts"].max() < va["ts"].min()          # no training target inside validation
        assert va["target_ts"].max() < te["ts"].min()          # no validation target inside test
        send = pd.Timestamp(meta[str(s)]["season_end"])
        assert te["ts"].max() <= send
        if len(dry):
            assert dry["ts"].min() > send


def test_pooled_exclusion_saved(saved: tuple[pd.DataFrame, dict]) -> None:
    a, _ = saved
    keep = a[(a["split"] == "train") & ~a["pooled_excluded_strict"]]
    for (_, sp), d in a[a["split"].isin(["val", "test", "test_dry"])].groupby(["sector", "split"]):
        lo, hi = d["ts"].min() - GAP, d["ts"].max() + GAP
        assert not ((keep["ts"] >= lo) & (keep["ts"] <= hi)).any()


def test_assign_option_c_synthetic() -> None:
    ts = pd.Series(pd.date_range("2025-03-01", periods=60 * 144, freq="10min"))
    tts = ts + pd.Timedelta(hours=24)
    send = ts.iloc[50 * 144]
    lab, c1, c2 = assign_option_c(ts, tts, send, 0.7, 0.85, GAP)
    assert (ts[lab == "train"] < c1 - GAP).all() and (tts[lab == "train"] < c1).all()
    assert (ts[lab == "val"] >= c1).all() and (ts[lab == "val"] < c2 - GAP).all()
    assert (ts[lab == "test"] >= c2).all() and (ts[lab == "test"] <= send).all()
    assert (ts[lab == "test_dry"] > send).all()


def test_pooled_exclusion_synthetic() -> None:
    t = pd.date_range("2025-03-01", periods=100, freq="6h")
    a = pd.DataFrame({"sector": [1] * 50 + [2] * 50, "ts": list(t[:50]) + list(t[:50]),
                      "split": ["train"] * 40 + ["val"] * 10 + ["train"] * 50})
    ex = pooled_exclusion(a, GAP, ["val"])
    lo, hi = a.loc[a["split"] == "val", "ts"].min() - GAP, a.loc[a["split"] == "val", "ts"].max() + GAP
    inside = (a["ts"] >= lo) & (a["ts"] <= hi)
    assert (ex == inside).all()
    assert ex[a["sector"] == 2].sum() > 0          # another sector's rows are excluded too


def test_purge_removes_overlaps() -> None:
    rng = np.random.default_rng(0)
    n = 500
    ts = np.array(pd.date_range("2025-03-01", periods=n, freq="1h"))
    start = ts - np.timedelta64(4, "h")
    end = ts + np.timedelta64(24, "h")
    groups = (np.arange(n) // 72)
    test_idx = np.where(np.isin(groups, [2, 5]))[0]
    train_idx = np.setdiff1d(np.arange(n), test_idx)
    kept = purge_train(train_idx, test_idx, groups, ts, start, end)
    for g in (2, 5):
        tt = ts[test_idx][groups[test_idx] == g]
        assert not np.any((start[kept] <= tt.max()) & (end[kept] >= tt.min()))
    assert len(kept) < len(train_idx)
