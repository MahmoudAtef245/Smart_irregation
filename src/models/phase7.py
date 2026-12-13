"""Phase 7: ablation (A-F), class weights (3b) and F1-aware trial choice (3c) under the Phase 4 L0 protocol.

Add-only follow-up (reports/PHASE7_PLAN.md, reports/PHASE7_DECISIONS.md). Nothing in Phase 4 is changed: the
data, folds, search spaces, metrics and models are imported from ``src.models.phase4`` and ``src.models.zoo``.
What is new here:

    WeightedCandidate   zoo.Candidate whose ``fit`` also accepts sample weights (3b)
    MonoETCandidate     Extra Trees with ``monotonic_cst`` = +1 on water_vol_to_24h (configuration E)
    tune7               the ``phase4.tune`` loop plus per-trial records (inner MAE per fold, inner F1-macro and
                        accuracy) as Optuna user attributes; objective, sampler and trial sequence unchanged (P7-D07)
    select_f1_aware     3c trial choice from the trial records only (inner folds; never outer test folds)
    run_chunk           runs (configuration, sector, seed, outer fold) tasks in parallel workers; ONLY the parent
                        process appends a finished task's record to tasks.jsonl (P7-D02); resume skips finished keys

Commands (reports/PHASE7_README.md):
    python -m src.models.phase7 --config configs/phase7.yaml --stage env
    python -m src.models.phase7 --config configs/phase7.yaml --stage verify-data [--dataset-root DIR]
    python -m src.models.phase7 --config configs/phase7.yaml --stage prepare [--dataset-root DIR]
    python -m src.models.phase7 --config configs/phase7.yaml --stage run --chunk gate_S3 --out DIR [--workers N]
    python -m src.models.phase7 --config configs/phase7.yaml --stage status --chunk gate_S3 --out DIR
    python -m src.models.phase7 --config configs/phase7.yaml --stage cache-manifest      # local, once
    python -m src.models.phase7 --config configs/phase7.yaml --stage build-zip [--commit HEAD]   # local
No results.csv / test_log.csv row is written by this module.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import re
import shutil
import sys
import time
import warnings
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path
from typing import Any, Callable

import numpy as np
import optuna
import pandas as pd
from joblib import Parallel, delayed, parallel_config
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.exceptions import ConvergenceWarning

from src.evaluation.metrics import regression_and_class_metrics
from src.features.engineered import ENG_FEATURES
from src.models import phase4
from src.models.zoo import HYBRIDS, SM, WATER_INPUTS, Candidate, make_estimator, suggest
from src.utils import PROJECT_ROOT, git_commit, load_config, set_seeds

optuna.logging.set_verbosity(optuna.logging.WARNING)
warnings.filterwarnings("ignore", message="The least populated class")

COMMIT_FILE = "PHASE7_COMMIT"          # written into the code zip (P7-D03); a zip has no .git
WEIGHTABLE = {"et", "et_mono", "rf", "dtree", "xgb", "xgb_mono", "hgb", "hgb_mono", "lgbm", "lgbm_mono"}
REPORTED_VERSIONS = ["numpy", "pandas", "scikit-learn", "xgboost", "optuna", "joblib", "scipy"]


# ============================================================================================ models
@dataclass
class WeightedCandidate(Candidate):
    """``zoo.Candidate`` with an optional ``sample_weight`` in ``fit`` (3b).

    The non-hybrid branch of ``Candidate.fit`` is repeated step by step (same estimator factory, same warning
    filters, same Δ target); the only difference is that the weights are passed to the estimator's ``fit``.
    With ``sample_weight=None`` the estimator is fitted exactly as ``Candidate.fit`` fits it (tested).
    """

    def build(self) -> Any:
        """The unfitted estimator (``zoo.make_estimator``, unchanged)."""
        return make_estimator(self.algo, self.params, self.features, self.seed, self.adamo_params)

    def fit(self, Xraw: pd.DataFrame, Xff: pd.DataFrame, y: np.ndarray,
            sample_weight: np.ndarray | None = None) -> "WeightedCandidate":
        if self.algo in HYBRIDS or self.algo == "persistence":
            if sample_weight is not None:
                raise ValueError(f"{self.algo}: sample weights are not supported")
            Candidate.fit(self, Xraw, Xff, y)
            return self
        if sample_weight is not None and self.algo not in WEIGHTABLE:
            raise ValueError(f"{self.algo}: sample weights are not supported (pipeline model)")
        sm = Xraw[SM].to_numpy(float)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            warnings.simplefilter("ignore", UserWarning)
            self.model = self.build()
            yy = y - sm if self.target == "delta" else y
            kw = {} if sample_weight is None else {"sample_weight": np.asarray(sample_weight, dtype=float)}
            self.model.fit(self._x(Xraw, Xff, self.features), yy, **kw)
        return self


@dataclass
class MonoETCandidate(WeightedCandidate):
    """Extra Trees with scikit-learn's ``monotonic_cst`` = +1 on every decision-water input (configuration E).

    Same estimator as ``zoo.make_estimator("et")`` (random_state = seed, n_jobs = 1, the ET search space) plus
    the constraint; raw inputs with native NaN handling, as ``et``. ``mono=False`` gives plain ET (tested equal).
    """

    mono: bool = True

    @property
    def native_nan(self) -> bool:            # same input view as "et" (zoo.TREE_NATIVE_NAN)
        return True

    def build(self) -> Any:
        cst = [1 if f in WATER_INPUTS else 0 for f in self.features] if self.mono else None
        return ExtraTreesRegressor(random_state=self.seed, n_jobs=1, monotonic_cst=cst, **self.params)


def space_algo(algo: str) -> str:
    """Search space used by ``zoo.suggest``: monotone ET uses the ET space (P7 plan §4)."""
    return "et" if algo == "et_mono" else algo


def make_model(cfg: dict, spec: dict, params: dict, feats: list[str], seed: int, s: int) -> Candidate:
    """The model of one configuration. Unweighted zoo algorithms are built by ``phase4.make_candidate`` itself
    (the exact Phase 4 object); weighted ones and monotone ET by the wrappers above."""
    algo = spec["algo"]
    if algo == "et_mono" and spec["target"] == "res24":          # Phase 8 step 8.1b (P8-D19), exploratory
        from src.models.phase8_residual import ResMonoETCandidate
        return ResMonoETCandidate(algo, spec["target"], dict(params), feats, seed=seed, adamo_params=cfg["adamo_xgb"])
    if algo == "et_mono":
        return MonoETCandidate(algo, spec["target"], dict(params), feats, seed=seed, adamo_params=cfg["adamo_xgb"])
    if spec.get("weighted"):
        return WeightedCandidate(algo, spec["target"], dict(params), feats, seed=seed, adamo_params=cfg["adamo_xgb"])
    return phase4.make_candidate(cfg, algo, spec["target"], params, feats, seed, s)


def class_weights(ycls: np.ndarray, clip: float) -> np.ndarray:
    """3b weights from the classes of the rows the model is fitted on only: w = 1 / share of the row's class,
    normalised to mean 1, then clipped at ``clip`` (no renormalisation after the clip; P7-D11)."""
    ycls = np.asarray(ycls)
    cls, cnt = np.unique(ycls, return_counts=True)
    share = dict(zip(cls.tolist(), (cnt / len(ycls)).tolist()))
    w = np.array([1.0 / share[c] for c in ycls.tolist()], dtype=float)
    w = w / w.mean()
    return np.minimum(w, clip)


def fit_predict7(cfg: dict, spec: dict, params: dict, data: dict, tr: np.ndarray, te: np.ndarray,
                 seed: int, s: int) -> np.ndarray:
    """Fit on rows ``tr`` (with 3b weights from ``tr`` only, if the configuration is weighted), predict ``te``."""
    c = make_model(cfg, spec, params, data["feats"], seed, s)
    if spec.get("weighted"):
        w = class_weights(data["ycls"][tr], cfg["phase7"]["weight_clip"])
        c.fit(data["Xraw"].iloc[tr], data["Xff"].iloc[tr], data["y"][tr], sample_weight=w)
    else:
        c.fit(data["Xraw"].iloc[tr], data["Xff"].iloc[tr], data["y"][tr])
    return np.asarray(c.predict(data["Xraw"].iloc[te], data["Xff"].iloc[te]), dtype=float)


# ============================================================================================ tuning
def tune7(cfg: dict, spec: dict, data: dict, tr: np.ndarray, s: int, seed: int, trials: int,
          record: bool = True) -> tuple[dict, list[dict], float]:
    """``phase4.tune`` with per-trial records (P7-D07).

    Same inner folds (``phase4.inner_folds``), search space (``zoo.suggest``), TPE sampler seed, objective (mean
    inner MAE computed exactly as in Phase 4) and trial count; no time cap (Phase 4 L0 never hit its cap).
    With ``record=True`` each trial also stores, as Optuna user attributes, the inner MAE of every inner fold and
    the inner F1-macro and accuracy of every inner fold (``regression_and_class_metrics``, primary definition, inner
    validation rows only). User attributes do not touch the sampler, so the trial sequence is the same with and
    without recording (tested). Returns (best parameters, trial records, longest trial in s).
    """
    folds = phase4.inner_folds(cfg, data, tr, seed, False)
    if spec.get("purge") == "strict":                   # P7-D26: inner training folds purged too
        folds = [(strict_purge(itr, iva, len(data["y"]), cfg["phase7"]["purge_rows"]), iva) for itr, iva in folds]
        if any(len(itr) == 0 for itr, _ in folds):
            raise ValueError("strict purge left an empty inner training fold")
    th = cfg["thresholds"][s]
    algo = spec["algo"]

    def objective(trial: optuna.Trial) -> float:
        p = suggest(trial, space_algo(algo))
        maes, f1s, accs = [], [], []
        for itr, iva in folds:
            try:
                pr = fit_predict7(cfg, spec, p, data, itr, iva, seed, s)
            except Exception as e:                              # a failing setting is just a bad trial
                if record:
                    trial.set_user_attr("error", f"{type(e).__name__}: {e}"[:300])
                return float("inf")
            if not np.all(np.isfinite(pr)):
                if record:
                    trial.set_user_attr("error", "non-finite prediction")
                return float("inf")
            maes.append(np.mean(np.abs(pr - data["y"][iva])))
            if record:
                m = regression_and_class_metrics(data["y"][iva], pr, th)
                f1s.append(m["F1_macro"])
                accs.append(m["Accuracy"])
        if record:
            trial.set_user_attr("inner_mae_folds", [float(v) for v in maes])
            trial.set_user_attr("inner_f1_folds", [float(v) for v in f1s])
            trial.set_user_attr("inner_acc_folds", [float(v) for v in accs])
            trial.set_user_attr("inner_f1", float(np.mean(f1s)))
            trial.set_user_attr("inner_acc", float(np.mean(accs)))
        return float(np.mean(maes))

    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=seed))
    study.optimize(objective, n_trials=1 if algo == "linear" else trials)
    recs = [{"number": t.number, "state": t.state.name, "value": t.value, "params": dict(t.params),
             "duration_s": t.duration.total_seconds() if t.duration is not None else None,
             **({"user_attrs": dict(t.user_attrs)} if record else {})} for t in study.trials]
    longest = max((r["duration_s"] for r in recs if r["duration_s"] is not None), default=0.0)
    return dict(study.best_params), recs, float(longest)


def strict_purge(tr: np.ndarray, te: np.ndarray, n: int, h: int) -> np.ndarray:
    """Plan §11-12 (P7-D26): drop from ``tr`` the ``h`` rows before and the ``h`` rows after every block of
    consecutive row positions in ``te`` (positions = rows of the sector's file in file order; the target of row i is
    the mean of rows i ... i + h). Clipped to [0, n). Returns the kept training positions in their original order."""
    tr, te = np.asarray(tr, dtype=int), np.sort(np.asarray(te, dtype=int))
    if len(te) == 0:
        return tr
    brk = np.where(np.diff(te) != 1)[0]
    starts, ends = np.r_[te[0], te[brk + 1]], np.r_[te[brk], te[-1]]
    bad = np.zeros(n, dtype=bool)
    for a, b in zip(starts, ends):
        bad[max(0, a - h):a] = True
        bad[b + 1:min(n, b + h + 1)] = True
    return tr[~bad[tr]]


def select_f1_aware(trials: list[dict], tol: float) -> dict:
    """3c: among complete trials with finite inner MAE <= (1 + tol) x the best inner MAE, the highest inner F1-macro;
    ties -> lower inner MAE, then lower trial number. Uses only the trial records (inner folds)."""
    ok = [t for t in trials if t.get("state") == "COMPLETE" and t.get("value") is not None
          and np.isfinite(t["value"]) and "inner_f1" in t.get("user_attrs", {})]
    if not ok:
        raise ValueError("no complete trial with an inner F1 record")
    best = min(t["value"] for t in ok)
    elig = [t for t in ok if t["value"] <= (1.0 + tol) * best]
    return sorted(elig, key=lambda t: (-t["user_attrs"]["inner_f1"], t["value"], t["number"]))[0]


# ============================================================================================ environment
def code_commit() -> str:
    """The commit of the code: PHASE7_COMMIT (code zip) or git HEAD (repository)."""
    f = PROJECT_ROOT / COMMIT_FILE
    return f.read_text(encoding="utf-8").strip() if f.exists() else git_commit()


def pinned_requirements(cfg: dict) -> dict[str, str]:
    out = {}
    for line in (PROJECT_ROOT / cfg["phase7"]["requirements"]).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*([A-Za-z0-9_.\-]+)==([^\s;#]+)", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def env_info(cfg: dict) -> dict:
    """Python, pinned-package versions, platform, CPU count and code commit (stored with every task record)."""
    pins = pinned_requirements(cfg)
    inst = {}
    for name in pins:
        try:
            inst[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            inst[name] = None
    return {"python": platform.python_version(), "platform": platform.platform(), "cpu_count": os.cpu_count(),
            "commit": code_commit(), "versions": {k: inst[k] for k in sorted(inst)},
            "kaggle": bool(os.environ.get("KAGGLE_KERNEL_RUN_TYPE")), "colab": "google.colab" in sys.modules}


def check_env(cfg: dict) -> dict:
    """Fail loudly (SystemExit) if any installed package version differs from requirements.txt."""
    e = env_info(cfg)
    pins = pinned_requirements(cfg)
    bad = {k: (v, e["versions"][k]) for k, v in pins.items()
           if e["versions"][k] is None or _norm(e["versions"][k]) != _norm(v)}
    print(f"Python {e['python']}  |  os.cpu_count() = {e['cpu_count']}  |  commit {e['commit']}")
    for k in REPORTED_VERSIONS:
        print(f"  {k:13s} {e['versions'].get(k)}  (pinned {pins.get(k)})")
    if bad:
        raise SystemExit("PINNED VERSION MISMATCH: " + "; ".join(f"{k}: pinned {a}, installed {b}"
                                                                 for k, (a, b) in bad.items()))
    print(f"all {len(pins)} pinned packages match requirements.txt")
    return e


def rebase_dataset(cfg: dict, root: str | Path | None) -> dict:
    """Point every dataset path at ``root`` (Kaggle / Colab input folder); configs/paths.yaml is not changed."""
    if root is None:
        return cfg
    cfg = copy.deepcopy(cfg)
    old = cfg["paths"]["dataset_root"]
    for k, v in list(cfg["paths"].items()):
        try:
            rel = v.relative_to(old)
        except ValueError:
            continue
        cfg["paths"][k] = Path(root) / rel
    return cfg


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        while b := fh.read(chunk):
            h.update(b)
    return h.hexdigest()


def sha256_lf(path: Path) -> str:
    """SHA-256 of a text file with CRLF normalised to LF: pandas writes os.linesep, so a cache written on Windows
    and one written on Linux differ only in line endings (P7-A01)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify_dataset(cfg: dict) -> pd.DataFrame:
    """SHA-256 of every file of reports/tables/phase4_dataset_manifest.csv; SystemExit on any mismatch or gap."""
    man = pd.read_csv(PROJECT_ROOT / cfg["phase7"]["dataset_manifest"])
    root = cfg["paths"]["dataset_root"]
    rows = []
    for r in man.itertuples():
        f = root / r.path
        got = sha256(f) if f.exists() else None
        rows.append({"path": r.path, "expected": r.sha256_ours, "found": got, "ok": got == r.sha256_ours})
        print(f"{'OK  ' if got == r.sha256_ours else 'FAIL'} {r.path}", flush=True)
    out = pd.DataFrame(rows)
    if not out["ok"].all():
        raise SystemExit(f"DATASET CHECK FAILED: {int((~out['ok']).sum())} of {len(out)} files missing or different")
    print(f"dataset check passed: {len(out)}/{len(out)} files, SHA-256 equal to the Phase 4 manifest")
    return out


def cache_paths(cfg: dict) -> dict[int, Path]:
    return {s: cfg["paths"]["interim_dir"] / "phase4" / f"trackR_eng_sector{s}.csv" for s in cfg["sectors"]}


def ref_cache_dir(cfg: dict) -> Path:
    return PROJECT_ROOT / cfg["phase7"]["ref_cache_dir"]


def install_ref_caches(cfg: dict) -> bool:
    """P7-D16: if the code zip carries the Phase 4 F1 caches (``ref_cache_dir``), put them where
    ``phase4.track_r_data`` reads its cache, replacing any cache built here. ``hour_sin``/``hour_cos``/``doy_sin``/
    ``doy_cos`` rebuilt on another CPU differ in the last bits (numpy sin/cos code path), so the inputs are taken
    from Phase 4 instead of rebuilt. Returns True if the reference caches were installed."""
    ref = ref_cache_dir(cfg)
    if not ref.is_dir():
        return False
    for s, f in cache_paths(cfg).items():
        src = ref / f.name
        if not src.exists():
            raise SystemExit(f"{ref} lacks {f.name}: rebuild the code zip")
        f.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, f)
    print(f"feature caches: the Phase 4 reference files from the code zip ({ref.name}/, P7-D16)", flush=True)
    return True


def prepare(cfg: dict) -> None:
    """Build the Track R F1 feature caches (``phase4.track_r_data``) and check them against the committed hashes.
    Where the code zip carries the Phase 4 caches, those are used instead of rebuilt ones (P7-D16)."""
    install_ref_caches(cfg)
    for s in cfg["sectors"]:
        phase4.track_r_data(cfg, s, "F1")
    man = pd.read_csv(PROJECT_ROOT / cfg["phase7"]["cache_manifest"]).set_index("sector")
    bad = []
    for s, f in cache_paths(cfg).items():
        got = sha256_lf(f)
        ok = got == man.loc[s, "sha256_lf"]
        print(f"{'OK  ' if ok else 'FAIL'} feature cache sector {s}: {got}", flush=True)
        if not ok:
            bad.append(s)
    if bad:
        raise SystemExit(f"FEATURE CACHE MISMATCH in sectors {bad}: the F1 inputs differ from the Phase 4 ones")
    print("feature caches equal to the Phase 4 caches (phase7_cache_manifest.csv)")


def cache_manifest(cfg: dict, scratch: Path) -> pd.DataFrame:
    """Local, once: rebuild the caches from the code into ``scratch`` and check they equal the Phase 4 caches;
    write reports/tables/phase7_cache_manifest.csv."""
    c2 = copy.deepcopy(cfg)
    c2["paths"]["interim_dir"] = scratch
    rows = []
    for s in cfg["sectors"]:
        e = phase4.track_r_engineered(c2, s, phase4.load_published(cfg, s))
        f = scratch / f"trackR_eng_sector{s}.csv"
        f.parent.mkdir(parents=True, exist_ok=True)
        e.to_csv(f, index=False)
        old = cache_paths(cfg)[s]
        rows.append({"sector": s, "file": f"data/interim/phase4/trackR_eng_sector{s}.csv", "sha256_lf": sha256_lf(f),
                     "rows": len(e), "equals_phase4_cache": sha256(old) == sha256(f) if old.exists() else None})
    out = pd.DataFrame(rows)
    out.to_csv(PROJECT_ROOT / cfg["phase7"]["cache_manifest"], index=False)
    print(out.to_string())
    if out["equals_phase4_cache"].eq(False).any():
        raise SystemExit("the rebuilt caches differ from data/interim/phase4: investigate before step 7.1")
    return out


# ============================================================================================ tasks
_DATA: dict[tuple[int, str], dict] = {}


def get_data(cfg: dict, s: int, fs: str) -> dict:
    if (s, fs) not in _DATA:
        _DATA[(s, fs)] = phase4.track_r_data(cfg, s, fs)
    return _DATA[(s, fs)]


def task_key(cid: str, s: int, seed: int, fold: int) -> str:
    return f"{cid}__s{s}__seed{seed}__fold{fold}"


def spec_of(cfg: dict, cid: str) -> dict:
    sp = dict(cfg["phase7"]["configs"][cid])
    if sp["kind"] == "f1sel":
        base = dict(cfg["phase7"]["configs"][sp["base"]])
        sp |= {k: base[k] for k in ("algo", "target", "fs", "weighted")}
    return sp


def chunk_tasks(cfg: dict, chunk: str) -> list[dict]:
    """Tasks of a named chunk of configs/phase7.yaml."""
    return tasks_from(cfg, cfg["phase7"]["chunks"][chunk], chunk)


def tasks_from(cfg: dict, ch: dict, name: str) -> list[dict]:
    """Tasks of a chunk spec {configs, sectors, seeds, folds, trials}; missing keys = the phase7 defaults.
    The notebook's parameter cell passes such a spec directly (no config edit, no new commit)."""
    P = cfg["phase7"]
    unknown = [c for c in ch["configs"] if c not in P["configs"]]
    if unknown:
        raise SystemExit(f"unknown configurations {unknown}; known: {list(P['configs'])}")
    if any(s not in cfg["sectors"] for s in ch.get("sectors", cfg["sectors"])):
        raise SystemExit(f"sectors must be in {cfg['sectors']}")
    if any(k not in P["folds"] for k in ch.get("folds", P["folds"])):
        raise SystemExit(f"folds must be in {P['folds']}")
    tasks = []
    for cid in ch["configs"]:
        for s in ch.get("sectors", cfg["sectors"]):
            for seed in ch.get("seeds", P["seeds"]):
                for k in ch.get("folds", P["folds"]):
                    tasks.append({"cid": cid, "s": int(s), "seed": int(seed), "fold": int(k),
                                  "trials": int(ch.get("trials", P["trials"])), "chunk": name})
    return sorted(tasks, key=lambda t: t["s"] == 3)          # the tiny sector last (stable otherwise)


def _num(v: Any) -> Any:
    return phase4._num(v)


def run_task7(cfg: dict, cid: str, s: int, seed: int, fold: int, trials: int, chunk: str,
              base_trials: list[dict] | None = None, env: dict | None = None) -> dict:
    """One (configuration, sector, seed, outer fold) task. Runs in a worker and RETURNS its record; it never
    writes the record file (the parent does, P7-D02). Deterministic: a re-run gives the same record."""
    set_seeds(seed)
    spec = spec_of(cfg, cid)
    data = get_data(cfg, s, spec["fs"])
    tr, te = phase4.outer_folds(cfg, data, seed, False)[fold]
    t0 = time.time()
    extra: dict[str, Any] = {}
    if spec.get("purge") == "strict":                   # P7-D26: outer training rows purged around the test blocks
        n_before = len(tr)
        tr = strict_purge(tr, te, len(data["y"]), cfg["phase7"]["purge_rows"])
        if len(tr) == 0:
            raise ValueError(f"{cid} s{s} seed {seed} fold {fold}: strict purge left no training rows")
        extra = {"train_rows_unpurged": int(n_before), "purge_rows": int(cfg["phase7"]["purge_rows"])}
    if spec["kind"] == "f1sel":
        if not base_trials:
            raise ValueError(f"{cid}: the base record {spec['base']} for s{s} seed {seed} fold {fold} is missing")
        pick = select_f1_aware(base_trials, cfg["phase7"]["f1sel_tol"])
        done = [x for x in base_trials if x.get("state") == "COMPLETE" and x.get("value") is not None]
        mae_choice = min(done, key=lambda x: (x["value"], x["number"]))       # what Optuna's best_trial picks
        params, trec, longest, n_tr, designed = dict(pick["params"]), [], 0.0, 0, 0
        extra |= {"f1sel_trial": pick["number"], "f1sel_inner_mae": pick["value"],
                 "f1sel_inner_f1": pick["user_attrs"]["inner_f1"], "mae_choice_trial": mae_choice["number"],
                 "mae_choice_inner_mae": mae_choice["value"],
                 "mae_choice_inner_f1": mae_choice.get("user_attrs", {}).get("inner_f1"),
                 "f1sel_equals_mae_choice": bool(pick["number"] == mae_choice["number"])}
    else:
        params, trec, longest = tune7(cfg, spec, data, tr, s, seed, trials, record=True)
        n_tr, designed = len(trec), (1 if spec["algo"] == "linear" else trials)
    p = fit_predict7(cfg, spec, params, data, tr, te, seed, s)
    met = regression_and_class_metrics(data["y"][te], p, cfg["thresholds"][s])
    return {"phase": "phase7", "level": cfg["phase7"]["level"], "chunk": chunk, "config": cid,
            "kind": spec["kind"], "algo": spec["algo"], "target": spec["target"], "fs": spec["fs"],
            "weighted": bool(spec.get("weighted", False)), "sector": s, "seed": seed, "fold": fold,
            "key": task_key(cid, s, seed, fold), "train_rows": int(len(tr)), "test_rows": int(len(te)),
            "n_trials": int(n_tr), "trials_designed": int(designed), "trial_s_max": longest,
            "params": {k: _num(v) for k, v in params.items()}, "params_raw": params, **extra,
            "time_s": time.time() - t0, **{k: _num(v) for k, v in met.items()},
            "te": [int(i) for i in te], "p": [float(v) for v in p], "trials": trec, "env": env or {}}


# ============================================================================================ record file
def read_records(path: Path) -> tuple[list[dict], int]:
    """Valid records of a tasks.jsonl (first record per key) and the number of unreadable lines."""
    recs, seen, bad = [], set(), 0
    if not path.exists():
        return recs, bad
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        if r["key"] not in seen:
            seen.add(r["key"])
            recs.append(r)
    return recs, bad


def repair_tail(path: Path) -> str:
    """Before appending: a last line cut off by a kill mid-write is moved to tasks.corrupt.jsonl, so the next
    record starts on a fresh line. Returns what was done."""
    if not path.exists() or path.stat().st_size == 0:
        return "nothing to repair"
    raw = path.read_bytes()
    if raw.endswith(b"\n"):
        return "clean"
    head, _, last = raw.rpartition(b"\n")
    try:
        json.loads(last.decode("utf-8"))
        with path.open("ab") as fh:                     # a complete record without its newline
            fh.write(b"\n")
        return "newline added"
    except (json.JSONDecodeError, UnicodeDecodeError):
        with (path.parent / "tasks.corrupt.jsonl").open("ab") as fh:
            fh.write(last + b"\n")
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(head + b"\n" if head else b"")
        tmp.replace(path)
        return "truncated last line moved to tasks.corrupt.jsonl"


def append_record(path: Path, rec: dict) -> None:
    """Parent only: one write of one full line, flushed and fsynced."""
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def _log(path: Path, msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}"
    print(line, flush=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def resolve_workers(cfg: dict, workers: int | None) -> int:
    """P7-D02: parallel tasks = os.cpu_count() unless given; printed by the caller."""
    w = workers if workers else cfg["phase7"]["workers"]
    return int(os.cpu_count() or 1) if w in (None, "auto") else int(w)


def base_trials_for(cfg: dict, tasks: list[dict], dirs: list[Path]) -> None:
    """Attach the recorded trials of the base configuration to every f1sel task (read by the parent)."""
    need = [t for t in tasks if cfg["phase7"]["configs"][t["cid"]]["kind"] == "f1sel"]
    if not need:
        return
    found: dict[str, list] = {}
    for d in dirs:
        for r in read_records(Path(d) / "L0" / "tasks.jsonl")[0]:
            found.setdefault(r["key"], r["trials"])
    for t in need:
        bk = task_key(cfg["phase7"]["configs"][t["cid"]]["base"], t["s"], t["seed"], t["fold"])
        if bk not in found:
            raise SystemExit(f"{task_key(t['cid'], t['s'], t['seed'], t['fold'])}: base record {bk} not found in "
                             f"{[str(d) for d in dirs]}")
        t["base_trials"] = found[bk]


def run_chunk(cfg: dict, tasks: list[dict], out: Path, workers: int,
              task_fn: Callable[..., dict] = run_task7, env: dict | None = None) -> None:
    """Run the unfinished tasks; the parent appends each returned record (P7-D02).

    Resume: a task is finished only when its full record line is in tasks.jsonl. A task interrupted mid-run
    (session end, kill) left no line, so it is simply run again from the start; tasks are deterministic, so the
    re-run gives the record the first run would have given. A line cut off mid-write is moved aside first.
    """
    d = Path(out) / cfg["phase7"]["level"]
    d.mkdir(parents=True, exist_ok=True)
    f, plog, lock = d / "tasks.jsonl", d / "progress.log", d / "RUNNING.lock"
    if lock.exists():
        pid = int(lock.read_text().split()[0])
        if pid != os.getpid() and phase4._pid_alive(pid):
            raise SystemExit(f"another process (PID {pid}) is running in {d}")
    lock.write_text(f"{os.getpid()} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    try:
        _log(plog, f"record file: {repair_tail(f)}")
        done = {r["key"] for r in read_records(f)[0]}
        todo = [t for t in tasks if task_key(t["cid"], t["s"], t["seed"], t["fold"]) not in done]
        _log(plog, f"START {len(tasks)} tasks, {len(tasks) - len(todo)} already done, {len(todo)} to run; "
                   f"workers {workers} (os.cpu_count() = {os.cpu_count()}), one thread per model, PID {os.getpid()}")
        t0, k = time.time(), 0

        def handle(r: dict) -> None:
            nonlocal k
            append_record(f, r)
            k += 1
            el = time.time() - t0
            _log(plog, f"{len(tasks) - len(todo) + k}/{len(tasks)} done  {r['key']}  {r['time_s']:.0f} s  "
                       f"MAE {r['MAE']:.3f}  elapsed {el / 60:.1f} min  ETA {el / k * (len(todo) - k) / 60:.0f} min")

        if workers <= 1:
            for t in todo:
                handle(task_fn(cfg, **t, env=env))
        else:
            with parallel_config(backend="loky", inner_max_num_threads=1):
                gen = Parallel(n_jobs=workers, return_as="generator_unordered")(
                    delayed(task_fn)(cfg, **t, env=env) for t in todo)
                for r in gen:
                    handle(r)
        _log(plog, f"ALL {len(tasks)} TASKS DONE")
    except BaseException as e:
        _log(plog, f"STOPPED: {type(e).__name__}: {e}. Rerun the same command to resume.")
        raise
    finally:
        lock.unlink(missing_ok=True)


def status(cfg: dict, tasks: list[dict], chunk: str, out: Path) -> pd.DataFrame:
    recs = {r["key"]: r for r in read_records(Path(out) / cfg["phase7"]["level"] / "tasks.jsonl")[0]}
    keys = [task_key(t["cid"], t["s"], t["seed"], t["fold"]) for t in tasks]
    n = sum(k in recs for k in keys)
    print(f"chunk {chunk}: {n}/{len(keys)} tasks done")
    return pd.DataFrame([{"key": k, "done": k in recs, "time_s": recs[k]["time_s"] if k in recs else None}
                         for k in keys])


# ============================================================================================ code zip
ZIP_EXCLUDE = ["data/interim", "data/processed", "models", "reports/figures", "reports/paper/figures",
               "reports/supervisor/figures", "notebooks/*.ipynb_checkpoints",
               "*.gz"]          # P7-D28: Kaggle decompresses .gz files inside an uploaded zip; no run needs them
FILES_LIST = "PHASE7_FILES.sha256"


def build_zip(cfg: dict, commit: str, out_dir: Path) -> Path:
    """P7-D03 / P7-D15: ``git archive`` of ``commit`` (without data, models and figures) plus PHASE7_COMMIT and a
    per-file SHA-256 list; prints and stores the zip's SHA-256. The working tree must be clean.
    P7-D16: also adds the five Phase 4 F1 caches (``data/interim/phase4/trackR_eng_sector*.csv``, gitignored) under
    ``ref_cache_dir``, after checking each against ``phase7_cache_manifest.csv``."""
    import subprocess
    import zipfile

    def git(*a: str) -> str:
        return subprocess.run(["git", *a], cwd=PROJECT_ROOT, capture_output=True, text=True, check=True).stdout
    full = git("rev-parse", commit).strip()
    if git("status", "--porcelain", "--untracked-files=no").strip():     # untracked files are never archived
        raise SystemExit("the working tree is not clean: commit first, then build the zip from that commit")
    out_dir.mkdir(parents=True, exist_ok=True)
    z = out_dir / f"farmguard_phase7_code_{full[:10]}.zip"
    spec = ["."] + [f":(exclude){x}" for x in ZIP_EXCLUDE]
    subprocess.run(["git", "archive", "--format=zip", "-o", str(z), full, "--", *spec], cwd=PROJECT_ROOT, check=True)
    man = pd.read_csv(PROJECT_ROOT / cfg["phase7"]["cache_manifest"]).set_index("sector")
    with zipfile.ZipFile(z, "a", zipfile.ZIP_DEFLATED) as zf:
        for s, f in cache_paths(cfg).items():
            if not f.exists() or sha256_lf(f) != man.loc[s, "sha256_lf"]:
                z.unlink()
                raise SystemExit(f"{f} is missing or differs from phase7_cache_manifest.csv: no zip built")
            zf.writestr(f"{cfg['phase7']['ref_cache_dir']}/{f.name}", f.read_bytes())
        names = sorted(n for n in zf.namelist() if not n.endswith("/"))
        lines = [f"{hashlib.sha256(zf.read(n)).hexdigest()}  {n}" for n in names]
        zf.writestr(COMMIT_FILE, full + "\n")
        zf.writestr(FILES_LIST, "\n".join(lines) + "\n")
    h = sha256(z)
    (out_dir / (z.name + ".sha256")).write_text(f"{h}  {z.name}\n", encoding="utf-8")
    print(f"commit {full}\nzip    {z}\nsize   {z.stat().st_size / 1e6:.2f} MB, {len(names)} files\nSHA-256 {h}")
    return z


# ============================================================================================ CLI
def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    ap.add_argument("--stage", required=True,
                    choices=["env", "verify-data", "prepare", "run", "status", "cache-manifest", "build-zip",
                             "water"])
    ap.add_argument("--chunk", help="a named chunk of configs/phase7.yaml, or the name of a custom chunk")
    ap.add_argument("--configs", nargs="*", help="custom chunk: configuration IDs (A, B, ...)")
    ap.add_argument("--sectors", nargs="*", type=int, help="custom chunk: sectors (default all)")
    ap.add_argument("--seeds", nargs="*", type=int, help="custom chunk: outer seeds (default 42-46)")
    ap.add_argument("--folds", nargs="*", type=int, help="custom chunk: outer folds (default 0-4)")
    ap.add_argument("--trials", type=int, help="custom chunk: Optuna trials (default 30)")
    ap.add_argument("--out", help="output folder (Kaggle: /kaggle/working/phase7)")
    ap.add_argument("--workers", type=int, default=None, help="parallel tasks (default: os.cpu_count())")
    ap.add_argument("--dataset-root", default=None, help="dataset folder on Kaggle / Colab")
    ap.add_argument("--commit", default="HEAD", help="build-zip: the commit to archive")
    ap.add_argument("--records", nargs="*", default=[], help="extra folders with base records for f1sel chunks; "
                    "water: the folder holding L0/tasks.jsonl (and phase4_R_pred/ for the reproduction R)")
    a = ap.parse_args(argv)
    cfg = rebase_dataset(load_config(a.config), a.dataset_root)
    out = Path(a.out) if a.out else PROJECT_ROOT / cfg["phase7"]["out_dir"]
    tasks: list[dict] = []
    if a.stage in ("run", "status"):
        if a.configs:
            spec = {"configs": a.configs} | {k: v for k, v in (("sectors", a.sectors), ("seeds", a.seeds),
                                                              ("folds", a.folds), ("trials", a.trials)) if v}
            tasks = tasks_from(cfg, spec, a.chunk or "custom")
        elif a.chunk:
            tasks = chunk_tasks(cfg, a.chunk)
        else:
            raise SystemExit("give --chunk NAME (configs/phase7.yaml) or --configs ...")
    if a.stage == "env":
        check_env(cfg)
    elif a.stage == "verify-data":
        verify_dataset(cfg)
    elif a.stage == "prepare":
        prepare(cfg)
    elif a.stage == "cache-manifest":
        cache_manifest(cfg, PROJECT_ROOT / cfg["phase7"]["out_dir"] / "cache_check")
    elif a.stage == "build-zip":
        build_zip(cfg, a.commit, PROJECT_ROOT / "data" / "external" / "phase7_kaggle")
    elif a.stage == "status":
        status(cfg, tasks, a.chunk or "custom", out)
    elif a.stage == "water":                   # step 7.2 item 4 on the platform that trained the models (P7-D17)
        from src.evaluation.phase7_analysis import ABLATION, water_response
        env = check_env(cfg)
        prepare(cfg)
        if len(a.records) != 1:
            raise SystemExit("water: give --records with exactly one folder holding L0/tasks.jsonl")
        rd = Path(a.records[0])
        if a.seeds:                                     # P7-D27: water check of the step 7.5 records (one seed)
            if len(a.seeds) != 1:
                raise SystemExit("water: give at most one --seeds value")
            cfg["phase7"]["water"]["seed"] = int(a.seeds[0])
        w = resolve_workers(cfg, a.workers)
        out.mkdir(parents=True, exist_ok=True)
        (out / "env_water.json").write_text(json.dumps(env | {"workers": w}, indent=1), encoding="utf-8")
        water_response(cfg, rd / "L0" / "tasks.jsonl", a.configs or ABLATION + ["R"], out, w,
                       rd / "phase4_R_pred" if (rd / "phase4_R_pred").is_dir() else None)
    else:
        env = check_env(cfg)                       # fail loudly before any task
        prepare(cfg)
        w = resolve_workers(cfg, a.workers)
        print(f"parallel tasks: {w} (os.cpu_count() = {os.cpu_count()})", flush=True)
        base_trials_for(cfg, tasks, [out] + [Path(x) for x in a.records])
        out.mkdir(parents=True, exist_ok=True)
        (out / f"env_{a.chunk or 'custom'}.json").write_text(json.dumps(env | {"workers": w}, indent=1), encoding="utf-8")
        run_chunk(cfg, tasks, out, w, env=env | {"workers": w})


if __name__ == "__main__":
    main()
