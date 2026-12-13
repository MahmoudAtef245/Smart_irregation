"""Phase 8 step 8.1: simple baselines on exactly the Phase 7 outer test folds (reports/PHASE8_PLAN.md).

Baselines (P8-D03 ... P8-D07, P8-D13):
    Persist-Last   y_hat(t) = soil_moisture(t) of the published row
    Persist-24h    y_hat(t) = sm_mean_24h(t) (existing feature, 144 ten-minute slots ending at t, row t included);
                   where it is missing, soil_moisture(t) (fallback rows counted in the record)
    Ridge-Base     Ridge on F0, Ridge-Eng on F1: one-hot(quarter, day_period) fitted on the training rows;
                   every other input imputed with the training median and standardised; alpha from a 13-value log
                   grid by the mean inner MAE of phase4.inner_folds (ties -> larger alpha)
    Ridge-*-pg     the same with phase7.strict_purge (143 rows) on the outer and every inner training fold

Every record holds the test rows, the predictions, every metric (record metric code), the environment with the
pinned package versions and the commit (P8-D16). Before a task is written, its test rows are compared with the
Phase 7 record of the reference configuration for the same (sector, seed, fold) (P8-D02); a difference stops
the run.

    python -m src.models.phase8_baselines --run persist
    python -m src.models.phase8_baselines --run ridge
    python -m src.models.phase8_baselines --run ridge_pg
    python -m src.models.phase8_baselines --run ridge_ext        # P8-D18: extended alpha grid 1e-3 ... 1e5
    python -m src.models.phase8_baselines --run ridge_ext_pg

Resume: finished keys in the record file are skipped. Nothing in Phase 4 / Phase 7 is written.
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.evaluation.metrics import regression_and_class_metrics
from src.models import phase4
from src.models.phase7 import append_record, env_info, get_data, read_records, strict_purge
from src.utils import PROJECT_ROOT, load_config, set_seeds


# ============================================================================================ models
def alpha_grid(cfg: dict, grid: str | None = None) -> list[float]:
    """P8-D06: 10^start ... 10^stop in steps of 10^step (13 values for -3 ... 3 by 0.5);
    ``grid="ext"``: the extended grid of P8-D18 (17 values, -3 ... 5)."""
    g = cfg["phase8"]["alpha_log10_ext" if grid == "ext" else "alpha_log10"]
    n = int(round((g["stop"] - g["start"]) / g["step"])) + 1
    return [float(10.0 ** (g["start"] + i * g["step"])) for i in range(n)]


def pick_alpha(scores: dict[float, float]) -> float:
    """Lowest mean inner MAE; ties -> the larger alpha (P8-D06)."""
    return max(scores, key=lambda a: (-scores[a], a))


class RidgeBaseline:
    """P8-D05 / P8-D13: one-hot categoricals + median-imputed, standardised other inputs + Ridge(alpha).

    Every transformer is fitted on the rows passed to ``fit`` only. Categories unseen in training give all zeros.
    A numeric column that is entirely missing in the training rows is dropped by the imputer and reported in
    ``dropped``.
    """

    def __init__(self, feats: list[str], categorical: list[str], alpha: float) -> None:
        self.feats = list(feats)
        self.cat = [c for c in feats if c in categorical]
        self.num = [c for c in feats if c not in categorical]
        self.alpha = float(alpha)
        self.dropped: list[str] = []

    def _check(self, X: pd.DataFrame) -> None:
        if self.cat and X[self.cat].isna().any().any():
            raise ValueError(f"missing values in categorical inputs {self.cat} (P8-D13: the run stops)")

    def fit(self, X: pd.DataFrame, y: np.ndarray) -> "RidgeBaseline":
        self._check(X)
        self.dropped = [c for c in self.num if X[c].isna().all()]
        pre = ColumnTransformer([
            ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), self.num),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), self.cat),
        ])
        self.model = Pipeline([("pre", pre), ("ridge", Ridge(alpha=self.alpha, fit_intercept=True))])
        self.model.fit(X[self.feats], np.asarray(y, dtype=float))
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        self._check(X)
        return np.asarray(self.model.predict(X[self.feats]), dtype=float)


def persistence(df: pd.DataFrame, te: np.ndarray, source: str, fallback: str | None) -> tuple[np.ndarray, int]:
    """P8-D03 / P8-D04: the prediction for test row t is ``df[source]`` at row t (``fallback`` where missing)."""
    p = df[source].to_numpy(float)[te]
    miss = ~np.isfinite(p)
    if miss.any():
        if fallback is None:
            raise ValueError(f"{source} is missing in {int(miss.sum())} test rows (P8-D03: the run stops)")
        p = p.copy()
        p[miss] = df[fallback].to_numpy(float)[te][miss]
        if not np.all(np.isfinite(p)):
            raise ValueError(f"{fallback} is missing too (the run stops)")
    return p, int(miss.sum())


# ============================================================================================ folds
def ridge_folds(cfg: dict, data: dict, tr: np.ndarray, te: np.ndarray, seed: int, purge: bool
                ) -> tuple[np.ndarray, list[tuple[np.ndarray, np.ndarray]], int]:
    """Outer training rows and inner folds; with ``purge`` both are cut by strict_purge (P8-D07).
    Returns (outer training rows, inner folds, outer training rows before the purge)."""
    n, h = len(data["y"]), cfg["phase7"]["purge_rows"]
    n_before = len(tr)
    if purge:
        tr = strict_purge(tr, te, n, h)
        if len(tr) == 0:
            raise ValueError("strict purge left no outer training rows")
    inner = phase4.inner_folds(cfg, data, tr, seed, False)
    if purge:
        inner = [(strict_purge(itr, iva, n, h), iva) for itr, iva in inner]
        if any(len(itr) == 0 for itr, _ in inner):
            raise ValueError("strict purge left an empty inner training fold")
    return tr, inner, n_before


def tune_ridge(cfg: dict, data: dict, inner: list[tuple[np.ndarray, np.ndarray]],
               grid: str | None = None) -> tuple[float, dict[float, float]]:
    """Mean inner MAE of every alpha; the chosen alpha (P8-D06)."""
    X, y, cat = data["Xraw"], data["y"], cfg["phase8"]["categorical"]
    scores = {}
    for a in alpha_grid(cfg, grid):
        maes = []
        for itr, iva in inner:
            p = RidgeBaseline(data["feats"], cat, a).fit(X.iloc[itr], y[itr]).predict(X.iloc[iva])
            maes.append(float(np.mean(np.abs(p - y[iva]))) if np.all(np.isfinite(p)) else float("inf"))
        scores[a] = float(np.mean(maes))
    return pick_alpha(scores), scores


# ============================================================================================ tasks
def task_key(cid: str, s: int, seed: int, fold: int) -> str:
    return f"{cid}__s{s}__seed{seed}__fold{fold}"


def run_tasks(cfg: dict, run: str) -> list[dict]:
    """The (configuration, sector, seed, fold) tasks of one run (P8-D08)."""
    P8, P7 = cfg["phase8"], cfg["phase7"]
    out = []
    for cid, spec in P8["configs"].items():
        if spec["run"] != run:
            continue
        seeds = P8["persist_seeds"] if spec["kind"] == "persist" else P8["ridge_seeds"]
        sectors = P8["pg_sectors"] if spec.get("purge") == "strict" else list(cfg["sectors"])
        for s in sectors:
            for seed in seeds:
                for k in P7["folds"]:
                    out.append({"cid": cid, "s": int(s), "seed": int(seed), "fold": int(k)})
    return out


def run_task8(cfg: dict, cid: str, s: int, seed: int, fold: int, env: dict) -> dict:
    """One baseline task; returns its record (the caller checks the folds and writes it)."""
    set_seeds(seed)
    spec = cfg["phase8"]["configs"][cid]
    fs = spec.get("fs", "F1")                 # persistence reads sm_mean_24h from the F1 view; folds do not depend on fs
    data = get_data(cfg, s, fs)
    tr, te = phase4.outer_folds(cfg, data, seed, False)[fold]
    t0 = time.time()
    extra: dict[str, Any] = {}
    if spec["kind"] == "persist":
        p, nfb = persistence(data["df"], te, spec["source"], spec.get("fallback"))
        extra = {"source": spec["source"], "fallback": spec.get("fallback"), "fallback_rows": nfb}
        n_train = 0
    else:
        purge = spec.get("purge") == "strict"
        tr, inner, n_before = ridge_folds(cfg, data, tr, te, seed, purge)
        alpha, scores = tune_ridge(cfg, data, inner, spec.get("grid"))
        m = RidgeBaseline(data["feats"], cfg["phase8"]["categorical"], alpha).fit(data["Xraw"].iloc[tr], data["y"][tr])
        p = m.predict(data["Xraw"].iloc[te])
        extra = {"fs": fs, "purge": spec.get("purge", "none"), "grid": spec.get("grid", "base"), "alpha": alpha,
                 "inner_mae_by_alpha": {f"{a:.6g}": v for a, v in scores.items()},
                 "dropped_columns": m.dropped, "inner_train_rows": [int(len(i)) for i, _ in inner]}
        if purge:
            extra |= {"train_rows_unpurged": int(n_before), "purge_rows": int(cfg["phase7"]["purge_rows"])}
        n_train = len(tr)
    met = regression_and_class_metrics(data["y"][te], p, cfg["thresholds"][s])
    return {"phase": "phase8", "config": cid, "kind": spec["kind"], "sector": s, "seed": seed, "fold": fold,
            "key": task_key(cid, s, seed, fold), "train_rows": int(n_train), "test_rows": int(len(te)), **extra,
            "time_s": time.time() - t0, **{k: (None if v is None else float(v)) for k, v in met.items()},
            "te": [int(i) for i in te], "p": [float(v) for v in p], "env": env}


def reference_te(cfg: dict) -> dict[tuple[int, int, int], np.ndarray]:
    """(sector, seed, fold) -> test rows of the Phase 7 records of the reference configuration (P8-D02)."""
    from src.evaluation.phase7_store import record_files
    ref = cfg["phase8"]["reference_config"]
    out = {}
    for f in record_files(cfg).values():
        recs, _ = read_records(f)
        for r in recs:
            if r["config"] == ref:
                out[(r["sector"], r["seed"], r["fold"])] = np.asarray(r["te"], dtype=int)
    return out


def check_fold(rec: dict, ref: dict[tuple[int, int, int], np.ndarray]) -> None:
    """Stop if the task's test rows differ from the Phase 7 reference record (P8-D02)."""
    k = (rec["sector"], rec["seed"], rec["fold"])
    if k not in ref:
        raise SystemExit(f"{rec['key']}: no Phase 7 reference record for sector/seed/fold {k}")
    if not np.array_equal(np.asarray(rec["te"], dtype=int), ref[k]):
        raise SystemExit(f"{rec['key']}: test rows differ from the Phase 7 record (P8-D02); the run stops")


def record_path(cfg: dict, run: str) -> Path:
    P8 = cfg["phase8"]
    return PROJECT_ROOT / P8["out_dir"] / P8["record_files"][run]


def run(cfg: dict, run_name: str) -> Path:
    path = record_path(cfg, run_name)
    path.parent.mkdir(parents=True, exist_ok=True)
    done = {r["key"] for r in read_records(path)[0]}
    tasks = [t for t in run_tasks(cfg, run_name) if task_key(t["cid"], t["s"], t["seed"], t["fold"]) not in done]
    print(f"{run_name}: {len(done)} records present, {len(tasks)} to run -> {path}", flush=True)
    env = env_info(cfg)
    ref = reference_te(cfg)
    t0 = time.time()
    for i, t in enumerate(tasks, 1):
        rec = run_task8(cfg, t["cid"], t["s"], t["seed"], t["fold"], env)
        check_fold(rec, ref)
        append_record(path, rec)
        if i % 25 == 0 or i == len(tasks):
            print(f"  {i}/{len(tasks)}  {rec['key']}  MAE {rec['MAE']:.4f}  ({time.time() - t0:.0f} s)", flush=True)
    mb = path.stat().st_size / 1e6
    if mb > cfg["phase8"]["max_file_mb"]:
        raise SystemExit(f"{path} is {mb:.1f} MB, over the {cfg['phase8']['max_file_mb']} MB limit")
    print(f"{run_name}: {path.stat().st_size / 2**20:.1f} MiB", flush=True)
    return path


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    ap.add_argument("--run", required=True, choices=["persist", "ridge", "ridge_pg", "ridge_ext", "ridge_ext_pg"])
    a = ap.parse_args(argv)
    run(load_config(a.config), a.run)


if __name__ == "__main__":
    main()
