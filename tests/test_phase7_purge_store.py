"""Tests for the strict purge (plan §11-12, P7-D26) and the per-step record files (P7-D25)."""
import json

import numpy as np
import pytest

from src.evaluation.phase7_merge import store_dir
from src.evaluation.phase7_store import read_all
from src.models.phase7 import strict_purge


def test_strict_purge_removes_h_rows_on_both_sides_of_every_block() -> None:
    n, h = 1000, 143
    te = np.r_[np.arange(300, 400), np.arange(700, 710)]
    tr = np.setdiff1d(np.arange(n), te)
    kept = strict_purge(tr, te, n, h)
    removed = set(tr) - set(kept)
    expect = set(range(157, 300)) | set(range(400, 543)) | set(range(557, 700)) | set(range(710, 853))
    assert removed == expect
    assert 156 in kept and 543 in kept and 556 in kept and 853 in kept   # first rows outside the windows stay
    assert not set(kept) & set(te)


def test_strict_purge_clips_at_the_edges_and_keeps_order() -> None:
    n, h = 300, 143
    te = np.arange(0, 10)
    tr = np.arange(10, n)[::-1]
    kept = strict_purge(tr, te, n, h)
    assert kept.min() == 153 and list(kept) == sorted(kept, reverse=True)


def test_strict_purge_target_windows_do_not_overlap_after_purge() -> None:
    n, h = 2000, 143
    rng = np.random.default_rng(0)
    te = np.sort(rng.choice(n, 300, replace=False))
    tr = np.setdiff1d(np.arange(n), te)
    kept = strict_purge(tr, te, n, h)
    for j in kept:            # window of j = rows j .. j+h; no test row inside it, no test window reaching j
        assert not np.any((te >= j - h) & (te <= j + h))


def _cfg(tmp_path, files: dict) -> dict:
    return {"phase7": {"record_files": files, "out_dir": str(tmp_path), "frozen_main": "x"}}


def test_store_dir_refuses_the_frozen_main_file(tmp_path) -> None:
    cfg = _cfg(tmp_path, {"main": "L0/tasks.jsonl", "s75": "s75/L0/tasks.jsonl"})
    with pytest.raises(SystemExit):
        store_dir(cfg, "main")
    with pytest.raises(SystemExit):
        store_dir(cfg, "unknown")
    assert store_dir(cfg, "s75") == tmp_path / "s75" / "L0"


def test_read_all_refuses_a_key_in_two_files(tmp_path) -> None:
    for d, keys in (("L0", ["a", "b"]), ("s75/L0", ["c", "a"])):
        (tmp_path / d).mkdir(parents=True)
        (tmp_path / d / "tasks.jsonl").write_text(
            "".join(json.dumps({"key": k, "config": "E"}) + "\n" for k in keys), encoding="utf-8")
    cfg = _cfg(tmp_path, {"main": "L0/tasks.jsonl", "s75": "s75/L0/tasks.jsonl"})
    with pytest.raises(SystemExit):
        read_all(cfg)
    (tmp_path / "s75/L0/tasks.jsonl").write_text(json.dumps({"key": "c", "config": "E"}) + "\n", encoding="utf-8")
    assert sorted(r["key"] for r in read_all(cfg)) == ["a", "b", "c"]
