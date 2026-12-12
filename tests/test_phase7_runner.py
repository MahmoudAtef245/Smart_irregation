"""Phase 7 task runner and merge script: only the parent writes records; resume after an interrupted task or a
line cut off mid-write; the merge refuses duplicates, missing tasks and mixed environments (P7-D02)."""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pytest

from src.evaluation import phase7_merge
from src.models import phase4, phase7
from src.utils import load_config

CFG = load_config("configs/phase7.yaml")
ENV = {"commit": "abc", "python": "3.11.7", "versions": {"numpy": "2.4.6"}}


def stub_task(cfg: dict, cid: str, s: int, seed: int, fold: int, trials: int, chunk: str,
              base_trials: list | None = None, env: dict | None = None) -> dict:
    """Stands in for run_task7 (same signature): returns a record, never touches a file."""
    if os.environ.get("PHASE7_STUB_INTERRUPT") == f"{cid}{fold}":
        raise KeyboardInterrupt("simulated session end while this task runs")
    return {"key": phase7.task_key(cid, s, seed, fold), "config": cid, "sector": s, "seed": seed, "fold": fold,
            "time_s": 0.0, "MAE": 1.0, "worker_pid": os.getpid(), "env": env}


def _tasks(n: int) -> list[dict]:
    return [{"cid": "A", "s": 3, "seed": 42, "fold": k, "trials": 1, "chunk": "t"} for k in range(n)]


def test_run_task7_never_receives_the_record_file() -> None:
    """Structural guarantee: the worker function has no path argument; only run_chunk (parent) appends."""
    import inspect
    assert not {"out", "path", "f"} & set(inspect.signature(phase7.run_task7).parameters)


def test_parallel_workers_parent_writes(tmp_path: Path) -> None:
    phase7.run_chunk(CFG, _tasks(5), tmp_path, workers=2, task_fn=stub_task, env=ENV)
    recs, bad = phase7.read_records(tmp_path / "L0" / "tasks.jsonl")
    assert bad == 0 and sorted(r["fold"] for r in recs) == [0, 1, 2, 3, 4]
    assert all(r["worker_pid"] != os.getpid() for r in recs)          # computed in workers, written by the parent
    assert not (tmp_path / "L0" / "RUNNING.lock").exists()


def test_resume_after_interrupt_and_cut_line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    d = tmp_path / "L0"
    # 1) session ends while fold 2 runs: folds 0 and 1 are recorded, fold 2 left nothing
    monkeypatch.setenv("PHASE7_STUB_INTERRUPT", "A2")
    with pytest.raises(KeyboardInterrupt):
        phase7.run_chunk(CFG, _tasks(4), tmp_path, workers=1, task_fn=stub_task, env=ENV)
    recs, _ = phase7.read_records(d / "tasks.jsonl")
    assert [r["fold"] for r in recs] == [0, 1]
    assert not (d / "RUNNING.lock").exists()
    assert "STOPPED" in (d / "progress.log").read_text(encoding="utf-8")
    # 2) also a record cut off mid-write (kill during the write of fold 3's line)
    with (d / "tasks.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(stub_task(CFG, "A", 3, 42, 3, 1, "t"))[:40])
    # 3) resume: the cut line is moved aside, folds 0-1 are skipped, folds 2-3 run once
    monkeypatch.delenv("PHASE7_STUB_INTERRUPT")
    phase7.run_chunk(CFG, _tasks(4), tmp_path, workers=1, task_fn=stub_task, env=ENV)
    lines = (d / "tasks.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["fold"] for x in lines] == [0, 1, 2, 3]       # every line valid, no repeat
    assert len((d / "tasks.corrupt.jsonl").read_text(encoding="utf-8").splitlines()) == 1
    log = (d / "progress.log").read_text(encoding="utf-8")
    assert "truncated last line moved" in log and "2 already done, 2 to run" in log


def _fake_records(cid: str = "D") -> list[dict]:
    d = phase7.get_data(CFG, 3, "F0")
    out = []
    for k, (tr, te) in enumerate(phase4.outer_folds(CFG, d, 42, False)):
        out.append({"key": phase7.task_key(cid, 3, 42, k), "config": cid, "kind": "tune", "sector": 3, "seed": 42,
                    "fold": k, "te": [int(i) for i in te], "p": [1.0] * len(te), "params": {"a": 1.0},
                    "n_trials": 1, "trials_designed": 1,
                    "trials": [{"state": "COMPLETE", "value": 1.0, "user_attrs": {"inner_f1": 0.5}}],
                    "env": dict(ENV)})
    return out


def _cfg(tmp: Path) -> dict:
    return CFG | {"phase7": CFG["phase7"] | {"out_dir": str(tmp / "merged")}}


def _write(folder: Path, recs: list[dict]) -> Path:
    (folder / "L0").mkdir(parents=True)
    (folder / "L0" / "tasks.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    return folder


def test_merge_accepts_valid_and_writes_pred(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(phase7_merge.subprocess, "run", lambda *a, **k: None)   # single commit: git not called
    src = _write(tmp_path / "z1", _fake_records())
    recs = phase7_merge.merge(_cfg(tmp_path), [src], [])
    assert len(recs) == 5
    z = np.load(tmp_path / "merged" / "L0" / "pred" / "D__s3__seed42__fold0.npz")
    r0 = next(r for r in recs if r["fold"] == 0)
    assert np.array_equal(z["te"], r0["te"]) and np.array_equal(z["p"], r0["p"])


def test_merge_refuses_duplicates_missing_and_mixed_versions(tmp_path: Path) -> None:
    a = _write(tmp_path / "z1", _fake_records())
    b = _write(tmp_path / "z2", _fake_records()[:1])
    with pytest.raises(SystemExit, match="duplicate task"):
        phase7_merge.merge(_cfg(tmp_path), [a, b], [])
    with pytest.raises(SystemExit, match="missing tasks"):
        phase7_merge.merge(_cfg(tmp_path), [a], ["gate_S2"])
    bad = _fake_records()
    bad[1]["env"] = ENV | {"versions": {"numpy": "2.0.0"}}
    c = _write(tmp_path / "z3", bad)
    with pytest.raises(SystemExit, match="versions"):
        phase7_merge.merge(_cfg(tmp_path), [c], [])
    wrong = _fake_records()
    wrong[0]["te"] = wrong[0]["te"][:-1]
    e = _write(tmp_path / "z4", wrong)
    with pytest.raises(SystemExit, match="outer test rows differ"):
        phase7_merge.merge(_cfg(tmp_path), [e], [])


def test_ref_caches_replace_rebuilt_ones(tmp_path):
    """P7-D16: reference caches shipped in the code zip replace a cache built on this machine, byte for byte."""
    import copy as _copy
    from src.models import phase7 as p7
    from src.utils import load_config
    cfg = _copy.deepcopy(load_config("configs/phase7.yaml"))
    cfg["paths"]["interim_dir"] = tmp_path / "interim"
    cfg["phase7"]["ref_cache_dir"] = str(tmp_path / "ref")
    assert p7.install_ref_caches(cfg) is False            # no reference folder: nothing happens
    (tmp_path / "ref").mkdir()
    for s, f in p7.cache_paths(cfg).items():
        (tmp_path / "ref" / f.name).write_bytes(f"ref,{s}\r\n0.5,1\r\n".encode())
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("rebuilt,with,other,bits\n")
    assert p7.install_ref_caches(cfg) is True
    for s, f in p7.cache_paths(cfg).items():
        assert f.read_bytes() == f"ref,{s}\r\n0.5,1\r\n".encode()
