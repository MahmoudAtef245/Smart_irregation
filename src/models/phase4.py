"""Phase 4: candidates vs the Adamo reproduction under the paper's own protocol (Track R), nested CV.

Reviewer decisions R-42 ... R-47; design DECISIONS D-39 ... D-44.

    Track R   published preprocessed files, published row-window target, published volumes
    outer CV  StratifiedGroupKFold(5, shuffle, seed) on 3-day groups, seeds 42-46 (identical to Phase 1 L0)
    inner CV  StratifiedGroupKFold(3, shuffle, seed) inside each outer training fold (R-43)
    L1        the same with every training set purged (Phase 1 purge_train)

Stages (R-49: each long stage is a standalone, resumable process; one task = (configuration, sector,
seed, outer fold); every finished task is appended at once to data/interim/phase4/<level>/tasks.jsonl,
its predictions to .../pred/<key>.npz, progress to .../progress.log; rerunning a stage skips finished tasks):
    python -m src.models.phase4 --config configs/phase4.yaml --stage pilot    # timing only -> time estimate
    python -m src.models.phase4 --config configs/phase4.yaml --stage screen   # 66 configs, seed 42, 10 trials
    python -m src.models.phase4 --config configs/phase4.yaml --stage finals_chain  # R-51: the three steps below
    python -m src.models.phase4 --config configs/phase4.yaml --stage robust_first  # step 1: L1, ET-level-F1 + reproduction
    python -m src.models.phase4 --config configs/phase4.yaml --stage final         # step 2: L0, top 5, 5 seeds, 30 trials
    python -m src.models.phase4 --config configs/phase4.yaml --stage robust_top2   # step 3: L1, rest of the L0-final top 2
    python -m src.models.phase4 --config configs/phase4.yaml --stage status --of finals_chain
    python -m src.models.phase4 --config configs/phase4.yaml --stage tables
No Phase 3 file and no test_log row is read or written.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import time
import warnings
from typing import Any

import numpy as np
import optuna
import pandas as pd
from joblib import Parallel, delayed, parallel_config
from sklearn.model_selection import StratifiedGroupKFold

from src.data.load import feature_sets, load_published
from src.data.split import block_groups, purge_train
from src.evaluation.metrics import regression_and_class_metrics
from src.evaluation.runlog import append_results
from src.features.engineered import ENG_FEATURES, build_engineered
from src.features.trackm import agronomic_class
from src.models.adamo import make_adamo
from src.models.phase2 import ff_view, water_coeffs
from src.models.zoo import Candidate, suggest
from src.utils import load_config, set_seeds

warnings.filterwarnings("ignore", message="The least populated class")
optuna.logging.set_verbosity(optuna.logging.WARNING)
REPRO = "adamo_repro"
PERSIST = "persistence"
METRICS4 = ["MAE", "R2", "F1_macro", "Accuracy"]
HIGHER_BETTER = {"MAE": False, "R2": True, "F1_macro": True, "Accuracy": True}


# --------------------------------------------------------------------------------------------- data
def track_r_engineered(cfg: dict, s: int, d: pd.DataFrame) -> pd.DataFrame:
    """D-39: the D-20 engineered features computed from the published preprocessed rows only (past-only)."""
    step = f"{cfg['sampling_minutes']}min"
    g = d.set_index("ts")
    grid = g.reindex(pd.date_range(g.index.min(), g.index.max(), freq=step))
    grid["irrigation_duration_minutes"] = grid["irrigation_duration_minutes"].fillna(0.0)
    c = copy.deepcopy(cfg)
    c["flow_rate"] = {k: cfg["phase4"]["published_flow_rate"] for k in cfg["sectors"]}
    f = build_engineered(grid, grid["soil_moisture"], s, c)
    return f.reindex(d["ts"]).reset_index(drop=True)


def track_r_data(cfg: dict, s: int, fs: str) -> dict[str, Any]:
    """Rows, inputs, target, groups, classes and information intervals of one sector (D-39, D-43)."""
    d = load_published(cfg, s)
    feats = feature_sets(cfg)[fs]
    if any(f in ENG_FEATURES for f in feats):
        cache = cfg["paths"]["interim_dir"] / "phase4" / f"trackR_eng_sector{s}.csv"
        if cache.exists():
            e = pd.read_csv(cache)
        else:
            cache.parent.mkdir(parents=True, exist_ok=True)
            e = track_r_engineered(cfg, s, d)
            tmp = cache.with_suffix(f".{os.getpid()}.tmp")       # atomic write: no reader sees a partial file
            e.to_csv(tmp, index=False)
            tmp.replace(cache)
        d = pd.concat([d, e[ENG_FEATURES]], axis=1)
    n = len(d)
    ts = d["ts"].to_numpy()
    i = np.arange(n)
    pr, hr = cfg["cv"]["past_rows_trackR"], cfg["cv"]["horizon_rows_trackR"]
    info_start = ts[np.clip(i - (pr - 1), 0, n - 1)]
    if any(f in ENG_FEATURES for f in feats):
        info_start = np.minimum(info_start, (d["ts"] - pd.Timedelta(hours=cfg["phase4"]["f1_lookback_hours"])).to_numpy())
    y = d["target_mean_24h"].to_numpy(float)
    return {"df": d, "feats": feats, "Xraw": d[feats], "Xff": ff_view(d, feats, cfg["ffill_max_hours"]), "y": y,
            "ts": d["ts"], "groups": block_groups(d["ts"], cfg["cv"]["block_days"]),
            "ycls": agronomic_class(y, cfg["thresholds"][s]),
            "info_start": info_start, "info_end": ts[np.clip(i + hr - 1, 0, n - 1)]}


def outer_folds(cfg: dict, data: dict, seed: int, purge: bool) -> list[tuple[np.ndarray, np.ndarray]]:
    """The Phase 1 L0 call (identical folds for every candidate); L1 purges the training rows."""
    sgkf = StratifiedGroupKFold(n_splits=cfg["cv"]["n_splits"], shuffle=True, random_state=seed)
    out = []
    for tr, te in sgkf.split(data["Xraw"], data["ycls"], data["groups"]):
        if purge:
            tr = purge_train(tr, te, data["groups"], data["ts"].to_numpy(), data["info_start"], data["info_end"])
        out.append((tr, te))
    return out


def inner_folds(cfg: dict, data: dict, tr: np.ndarray, seed: int, purge: bool) -> list[tuple[np.ndarray, np.ndarray]]:
    """R-43: grouped, stratified 3-fold CV inside the outer training rows (indices into the full sector)."""
    sgkf = StratifiedGroupKFold(n_splits=cfg["phase4"]["inner_folds"], shuffle=True, random_state=seed)
    out = []
    for a, b in sgkf.split(tr, data["ycls"][tr], data["groups"][tr]):
        itr, iva = tr[a], tr[b]
        if purge:
            itr = purge_train(itr, iva, data["groups"], data["ts"].to_numpy(), data["info_start"], data["info_end"])
        out.append((itr, iva))
    return out


# --------------------------------------------------------------------------------------------- models
def make_candidate(cfg: dict, algo: str, target: str, params: dict, feats: list[str], seed: int, s: int) -> Candidate:
    a = water_coeffs(cfg)[s] if algo == "hybrid" else 0.0
    return Candidate(algo, target, params, feats, seed=seed, a=a, adamo_params=cfg["adamo_xgb"])


def fit_predict(c: Candidate, data: dict, tr: np.ndarray, te: np.ndarray) -> np.ndarray:
    c.fit(data["Xraw"].iloc[tr], data["Xff"].iloc[tr], data["y"][tr])
    return c.predict(data["Xraw"].iloc[te], data["Xff"].iloc[te])


def tune(cfg: dict, algo: str, target: str, data: dict, tr: np.ndarray, s: int, seed: int, trials: int,
         timeout: float | None, purge: bool, trial_cap: float | None = None) -> tuple[dict, int, float]:
    """Optuna TPE on the inner folds of one outer training fold (R-43).

    ``timeout`` caps the whole study (screen). ``trial_cap`` (finals, R-50 / D-47) is a per-trial safety net:
    if one trial takes longer, the study stops after it, so the task shows fewer trials than designed and is
    re-run without a cap. Returns the best parameters, the number of trials run and the longest trial (s).
    """
    folds = inner_folds(cfg, data, tr, seed, purge)
    feats = data["feats"]

    def objective(trial: optuna.Trial) -> float:
        p = suggest(trial, algo)
        maes = []
        for itr, iva in folds:
            try:
                pr = fit_predict(make_candidate(cfg, algo, target, p, feats, seed, s), data, itr, iva)
            except Exception:                                  # a failing setting is just a bad trial
                return float("inf")
            if not np.all(np.isfinite(pr)):
                return float("inf")
            maes.append(np.mean(np.abs(pr - data["y"][iva])))
        return float(np.mean(maes))

    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=seed))
    def guard(st: optuna.Study, tr_: optuna.trial.FrozenTrial) -> None:
        if trial_cap is not None and tr_.duration is not None and tr_.duration.total_seconds() > trial_cap:
            st.stop()

    study.optimize(objective, n_trials=1 if algo == "linear" else trials, timeout=timeout, callbacks=[guard])
    longest = max((t.duration.total_seconds() for t in study.trials if t.duration is not None), default=0.0)
    return dict(study.best_params), len(study.trials), float(longest)


STAGE_LEVEL = {"screen": "screen", "rescreen": "rescreen", "final": "L0", "robust_first": "L1", "robust_top2": "L1"}
CHAIN = ("robust_first", "final", "robust_top2")       # R-51 order (D-48)
RESULTS_LEVEL = {"screen": "P4-screen", "rescreen": "P4-rescreen", "L0": "P4-L0", "L1": "P4-L1"}
_DATA: dict[tuple[int, str], dict] = {}


def stage_dir(cfg: dict, level: str):
    return cfg["paths"]["interim_dir"] / "phase4" / level


def task_key(t: dict) -> str:
    return f"{t['algo']}__{t['target']}__{t['fs']}__s{t['s']}__seed{t['seed']}__fold{t['fold']}"


def _data(cfg: dict, s: int, fs: str) -> dict:
    """Per-worker cache of a sector's Track R data."""
    if (s, fs) not in _DATA:
        _DATA[(s, fs)] = track_r_data(cfg, s, fs)
    return _DATA[(s, fs)]


def _num(v: Any) -> Any:
    return float(v) if isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool) else v


def run_task(cfg: dict, level: str, algo: str, target: str, fs: str, s: int, seed: int, fold: int,
             trials: int, timeout: float | None, rerun: int = 0, trial_cap: float | None = None) -> dict:
    """One (configuration, sector, seed, outer fold) of the nested CV (R-49 resumable unit).

    Tunes on the outer training fold (inner CV), refits, scores the outer test fold, saves the fold's
    predictions to <stage dir>/pred/<key>.npz and returns a JSON-serialisable record.
    """
    set_seeds(seed)
    purge = level == "L1"
    data = _data(cfg, s, fs)
    tr, te = outer_folds(cfg, data, seed, purge)[fold]
    t0 = time.time()
    if algo == REPRO:                                       # Phase 1 model, unchanged (D-39)
        m = make_adamo(cfg, data["feats"], seed)
        m.fit(data["Xraw"].iloc[tr], data["y"][tr])
        p, params, n_tr, longest = m.predict(data["Xraw"].iloc[te]), {}, 0, 0.0
    elif algo == PERSIST:
        p, params, n_tr, longest = data["df"]["soil_moisture"].to_numpy(float)[te], {}, 0, 0.0
    else:
        params, n_tr, longest = tune(cfg, algo, target, data, tr, s, seed, trials, timeout, purge, trial_cap)
        p = fit_predict(make_candidate(cfg, algo, target, params, data["feats"], seed, s), data, tr, te)
    rec = {"level": level, "algo": algo, "target": target, "fs": fs, "sector": s, "seed": seed, "fold": fold}
    key = task_key(rec | {"s": s})
    pdir = stage_dir(cfg, level) / "pred"
    pdir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(pdir / f"{key}.npz", te=te, p=np.asarray(p, float))
    met = regression_and_class_metrics(data["y"][te], p, cfg["thresholds"][s])
    designed = 0 if algo in (REPRO, PERSIST) else (1 if algo == "linear" else int(trials))
    return rec | {"key": key, "train_rows": int(len(tr)), "test_rows": int(len(te)), "n_trials": int(n_tr),
                  "trials_designed": designed, "trial_s_max": longest, "timeout_s": timeout, "trial_cap_s": trial_cap,
                  "rerun": int(rerun),
                  "params": {k: _num(v) for k, v in params.items()}, "time_s": time.time() - t0,
                  **{k: _num(v) for k, v in met.items()}}


def read_tasks(cfg: dict, level: str) -> pd.DataFrame:
    """Finished tasks of a stage: one record per key, the first one unless a later record is a re-run
    (higher ``rerun``, R-50), which supersedes it. A truncated last line is ignored."""
    f = stage_dir(cfg, level) / "tasks.jsonl"
    best: dict[str, dict] = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r["key"] not in best or r.get("rerun", 0) > best[r["key"]].get("rerun", 0):
                best[r["key"]] = r
    return pd.DataFrame(list(best.values()))


def unit_rows(cfg: dict, level: str) -> pd.DataFrame:
    """R-22 seed-level CV means: mean of the outer-fold scores per (configuration, sector, seed), complete units only."""
    t = read_tasks(cfg, level)
    if t.empty:
        return t
    g = t.groupby(["level", "algo", "target", "fs", "sector", "seed"])
    out = g[METRICS4].mean()
    out["n_folds"] = g.size()
    out["n_trials_mean"] = g["n_trials"].mean()
    out["time_s"] = g["time_s"].sum()
    out = out[out["n_folds"] == cfg["cv"]["n_splits"]].reset_index()
    return out


def _pid_alive(pid: int) -> bool:
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _log(path, msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}"
    print(line, flush=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def run_tasks(cfg: dict, level: str, tasks: list[dict], n_jobs: int | None = None) -> None:
    """Run the unfinished tasks in parallel; the parent appends each finished task to tasks.jsonl at once.

    Restart-safe: finished keys are skipped. A lock file stops two processes running the same stage.
    """
    d = stage_dir(cfg, level)
    d.mkdir(parents=True, exist_ok=True)
    lock, done_f, plog = d / "RUNNING.lock", d / "tasks.jsonl", d / "progress.log"
    if lock.exists():
        pid = int(lock.read_text().split()[0])
        if _pid_alive(pid) and pid != os.getpid():
            raise SystemExit(f"stage {level} is already running (PID {pid}); see {plog}")
    lock.write_text(f"{os.getpid()} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    try:
        for s_, fs_ in sorted({(t["s"], t["fs"]) for t in tasks}):   # build feature caches before the workers start
            track_r_data(cfg, s_, fs_)
        prev = read_tasks(cfg, level)
        # finished = a record exists with rerun >= the task's rerun (records written before R-50 count as rerun 0)
        done = dict(zip(prev["key"], prev.get("rerun", pd.Series(0, index=prev.index)).fillna(0))) if len(prev) else {}
        todo = [t for t in tasks if done.get(task_key(t), -1) < t.get("rerun", 0)]
        nj = n_jobs or cfg["n_jobs"]
        n_all, n_done = len(tasks), len(tasks) - len(todo)
        _log(plog, f"START stage {level}: {n_all} tasks, {n_done} already done, {len(todo)} to run, "
                   f"n_jobs {nj}, model threads 1, PID {os.getpid()}")
        t0, k = time.time(), 0
        with parallel_config(backend="loky", inner_max_num_threads=1):     # N-2: one thread per model
            gen = Parallel(n_jobs=nj, return_as="generator_unordered")(delayed(run_task)(cfg, **t) for t in todo)
            for r in gen:
                with done_f.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(r) + "\n")
                    fh.flush()
                    os.fsync(fh.fileno())
                if r["trials_designed"] and r["n_trials"] < r["trials_designed"]:           # R-50: log every cap hit
                    with (d / "cap_hits.jsonl").open("a", encoding="utf-8") as fh:
                        fh.write(json.dumps(r) + "\n")
                    _log(plog, f"CAP HIT {r['key']}: {r['n_trials']}/{r['trials_designed']} trials in "
                               f"{r['time_s']:.0f} s (study cap {r['timeout_s']} s, trial cap {r.get('trial_cap_s')} s, "
                               f"longest trial {r['trial_s_max']:.0f} s, rerun {r['rerun']})")
                k += 1
                el = time.time() - t0
                eta = el / k * (len(todo) - k)
                _log(plog, f"{n_done + k}/{n_all} done ({100 * (n_done + k) / n_all:.1f} %)  last {r['key']} "
                           f"{r['time_s']:.0f} s  elapsed {el / 60:.1f} min  ETA {eta / 60:.0f} min")
        _log(plog, f"ALL TASKS DONE for stage {level} ({n_all})")
    except BaseException as e:
        _log(plog, f"STOPPED: {type(e).__name__}: {e}. Rerun the same command to resume.")
        raise
    finally:
        lock.unlink(missing_ok=True)


def log_results(cfg: dict, level: str) -> pd.DataFrame:
    """One results.csv row per complete (configuration, sector, seed); rows already logged are not repeated."""
    res = unit_rows(cfg, level)
    log = res.rename(columns={"algo": "model", "target": "target_type", "fs": "feature_set",
                              "n_trials_mean": "n_trials", "time_s": "fit_time_s"}).drop(columns="n_folds")
    log["run_id"] = [f"p4-{r.level}-{r.model}-{r.target_type}-{r.feature_set}-s{r.sector}-seed{r.seed}"
                     for r in log.itertuples()]
    log["level"] = log["level"].map(RESULTS_LEVEL)
    log["track"] = "R"
    log["split"] = np.where(log["level"] == "P4-L1", "purged_sgkf_3day_nested", "paper_sgkf_3day_nested")
    log["eval"] = "cv_seed_mean"
    log["subset"] = "all"
    log["variant"] = "A_per_sector"
    rc = cfg["paths"]["results_csv"]
    if rc.exists():
        old = pd.read_csv(rc, usecols=lambda c: c == "run_id", low_memory=False)
        log = log[~log["run_id"].isin(set(old.get("run_id", [])))]
    if len(log):
        append_results(rc, log.to_dict("records"), cfg["config_file"])
    print(f"results.csv: {len(log)} new rows for level {level}")
    return res


# --------------------------------------------------------------------------------------------- stages
def configurations(cfg: dict) -> list[tuple[str, str, str]]:
    """D-41: Stage A algorithms (mlp -> mlp_ts) x {level, delta} x {F0, F1}, plus hybrid (delta) x {F0, F1}."""
    algos = [("mlp_ts" if a == "mlp" else a) for a in cfg["algorithms"]]
    out = [(a, t, fs) for fs in cfg["phase4"]["feature_sets"] for a in algos for t in ("level", "delta")]
    return out + [("hybrid", "delta", fs) for fs in cfg["phase4"]["feature_sets"]]


def pilot(cfg: dict) -> pd.DataFrame:
    """Timing only (no score is printed or saved): per configuration, one outer fold of the largest sector,
    2 random-sampler trials over the 3 inner folds + 1 refit -> wall-time estimate of every stage."""
    sizes = {s: len(load_published(cfg, s)) for s in cfg["sectors"]}
    big = max(sizes, key=sizes.get)
    scale = sum(sizes.values()) / sizes[big]
    P4 = cfg["phase4"]
    rows = []
    for algo, target, fs in configurations(cfg):
        data = track_r_data(cfg, big, fs)
        tr, te = outer_folds(cfg, data, cfg["seed"], False)[0]
        inner = inner_folds(cfg, data, tr, cfg["seed"], False)
        study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=cfg["seed"]))
        times = []
        for _ in range(2):
            t_ = study.ask()
            p = suggest(t_, algo)
            t0 = time.time()
            for itr, iva in inner:
                fit_predict(make_candidate(cfg, algo, target, p, data["feats"], cfg["seed"], big), data, itr, iva)
            times.append(time.time() - t0)
            study.tell(t_, 0.0)
        t0 = time.time()
        fit_predict(make_candidate(cfg, algo, target, p, data["feats"], cfg["seed"], big), data, tr, te)
        rows.append({"algo": algo, "target": target, "fs": fs, "trial_s": float(np.mean(times)),
                     "refit_s": time.time() - t0})
        print(rows[-1])
    t = pd.DataFrame(rows)
    nf = cfg["cv"]["n_splits"]

    def unit_cpu(r: Any, trials: int, cap: float) -> float:
        tr_ = 1 if r.algo == "linear" else trials
        return nf * (min(r.trial_s * tr_, cap) + r.refit_s) * scale       # 5 outer folds, all sectors

    t["screen_cpu_s"] = [unit_cpu(r, P4["screen_trials"], P4["screen_timeout_s"]) for r in t.itertuples()]
    t["final_cpu_s_per_seed"] = [unit_cpu(r, P4["final_trials"], P4["final_timeout_s"]) for r in t.itertuples()]
    eff = cfg["n_jobs"] * 0.75
    screen_wall = t["screen_cpu_s"].sum() / eff
    top = t.sort_values("final_cpu_s_per_seed", ascending=False)
    worst5 = top.head(P4["top_k"])["final_cpu_s_per_seed"].sum() * len(cfg["seeds"])
    typ5 = t["final_cpu_s_per_seed"].median() * P4["top_k"] * len(cfg["seeds"])
    t.to_csv(cfg["paths"]["tables_dir"] / "phase4_pilot_timing.csv", index=False)
    print(t.round(2).to_string())
    print(f"largest sector {big} ({sizes[big]} rows), row scale {scale:.2f}")
    print(f"screen: CPU {t['screen_cpu_s'].sum() / 60:.0f} min -> wall ~{screen_wall / 60:.0f} min")
    print(f"final L0 (top {P4['top_k']} x 5 seeds): wall ~{typ5 / eff / 60:.0f} min (median configs) "
          f"to ~{worst5 / eff / 60:.0f} min (5 slowest configs); L1 about the same again")
    return t


def finalists(cfg: dict) -> list[tuple[str, str, str]]:
    f = pd.read_csv(cfg["paths"]["tables_dir"] / "phase4_finalists.csv")
    return [(r.algo, r.target, r.fs) for r in f.itertuples()]


def stage_tasks(cfg: dict, stage: str) -> list[dict]:
    """Every (configuration, sector, seed, outer fold) task of a stage, slowest first (pilot timing).

    screen    66 configurations + references, seed 42, screen trials / cap (D-41)
    rescreen  R-50: capped configurations near the top, seed 42, the full screen trials, non-binding cap
    final         top-5 finalists + references, 5 seeds, 30 trials, safety cap only (R-50), L0
    robust_first  R-51 step 1: ``l1_first`` (ET-level-F1) + reproduction, same budget, L1
    robust_top2   R-51 step 3: the L0-final top 2 not yet in L1 (+ the reproduction, already done), L1
    """
    P4 = cfg["phase4"]
    level = STAGE_LEVEL[stage]
    if stage == "screen":
        confs, refs, seeds = configurations(cfg), [REPRO, PERSIST], [cfg["seed"]]
        trials, cap = P4["screen_trials"], P4["screen_timeout_s"]
    elif stage == "rescreen":
        lst = rescreen_list(cfg)
        confs = [(r.algo, r.target, r.fs) for r in lst[lst["r50_status"] == RESCREENED].itertuples()]
        refs, seeds, trials, cap = [], [cfg["seed"]], P4["screen_trials"], P4["rescreen_timeout_s"]
    else:
        if P4.get("final_n_jobs") is None or P4.get("final_safety_cap_s") is None:
            raise SystemExit("final_n_jobs and final_safety_cap_s must be set in configs/phase4.yaml at "
                             "Checkpoint 4a (N-2 identity test, R-50) before the finals")
        if stage == "robust_first":
            confs, refs = [tuple(P4["l1_first"])], [REPRO]
        elif stage == "robust_top2":
            confs, refs = step3_configs(final_rank(cfg), tuple(P4["l1_first"]), P4["robust_top_k"]), [REPRO]
        else:
            confs, refs = finalists(cfg), [REPRO, PERSIST]
        seeds, trials, cap = cfg["seeds"], P4["final_trials"], None       # R-50: budget = trials, no study cap
    units = [(a, t, fs, trials, cap) for a, t, fs in confs] + [(r, "level", "F0", 0, 0) for r in refs]
    tcap = P4.get("final_safety_cap_s") if level in ("L0", "L1") else None
    timing = cfg["paths"]["tables_dir"] / "phase4_pilot_timing.csv"
    cost = (pd.read_csv(timing).set_index(["algo", "target", "fs"])["trial_s"].to_dict() if timing.exists() else {})
    size = {s: len(load_published(cfg, s)) for s in cfg["sectors"]}
    tasks = [{"level": level, "algo": a, "target": t, "fs": fs, "s": s, "seed": seed, "fold": k,
              "trials": tr, "timeout": cap, "trial_cap": tcap if tr else None}
             for a, t, fs, tr, cap in units for s in cfg["sectors"] for seed in seeds
             for k in range(cfg["cv"]["n_splits"])]
    tasks.sort(key=lambda t: -cost.get((t["algo"], t["target"], t["fs"]), 0.0) * size[t["s"]])
    return tasks


def rank_final_units(units: pd.DataFrame, fin: list[tuple[str, str, str]], n_units: int) -> pd.DataFrame:
    """D-48 L0-final ranking: per finalist, the unweighted mean over sectors of the mean over seeds of the
    seed-level CV-mean MAE; ties broken by screen rank (the order of ``fin``). Every finalist needs ``n_units``
    complete (sector, seed) units, otherwise SystemExit."""
    rows = []
    for i, (a, t, f) in enumerate(fin, 1):
        g = units[(units["algo"] == a) & (units["target"] == t) & (units["fs"] == f)]
        if len(g) < n_units:
            raise SystemExit(f"L0 finals not complete for {a}-{t}-{f} ({len(g)}/{n_units} units): run --stage final")
        rows.append({"algo": a, "target": t, "fs": f, "screen_rank": i,
                     "mean_sector_MAE_L0": float(g.groupby("sector")["MAE"].mean().mean())})
    r = pd.DataFrame(rows).sort_values(["mean_sector_MAE_L0", "screen_rank"]).reset_index(drop=True)
    r.insert(0, "rank_L0", np.arange(1, len(r) + 1))
    return r


def final_rank(cfg: dict) -> list[tuple[str, str, str]]:
    """L0-final ranking of the finalists (D-48); writes phase4_final_rank.csv; returns the ranked list."""
    u = unit_rows(cfg, "L0")
    if u.empty:
        raise SystemExit("L0 finals not started: run --stage final")
    r = rank_final_units(u, finalists(cfg), len(cfg["sectors"]) * len(cfg["seeds"]))
    r.to_csv(cfg["paths"]["tables_dir"] / "phase4_final_rank.csv", index=False)
    return [(x.algo, x.target, x.fs) for x in r.itertuples()]


def step3_configs(ranked: list[tuple[str, str, str]], first: tuple[str, str, str], k: int) -> list[tuple[str, str, str]]:
    """R-51 step 3: the L0-final top k without the configuration already run in L1 at step 1."""
    return [c for c in ranked[:k] if c != first]


RESCREENED = "re-screened with full trials"
UNDER_TUNED = "under-tuned in screening"


def _scores(units: pd.DataFrame) -> pd.Series:
    """D-41 screening score per configuration: unweighted mean over the sectors of the seed-42 CV-mean MAE."""
    u = units[~units["algo"].isin([REPRO, PERSIST])]
    return u.groupby(["algo", "target", "fs"])["MAE"].mean()


def rescreen_list(cfg: dict) -> pd.DataFrame:
    """R-50: every capped screening configuration, with its trial counts and status.

    Re-screened if its score is better than, or within ``rescreen_margin`` (10 %) of, the 5th-place score;
    otherwise "under-tuned in screening". Deterministic given the finished screen.
    """
    sc = _scores(unit_rows(cfg, "screen")).sort_values()
    if len(sc) < len(configurations(cfg)):
        raise SystemExit("the screen is not complete")
    fifth = float(sc.iloc[cfg["phase4"]["top_k"] - 1])
    t = read_tasks(cfg, "screen")
    t = t[~t["algo"].isin([REPRO, PERSIST])].copy()
    designed = np.where(t["algo"] == "linear", 1, cfg["phase4"]["screen_trials"])
    t["capped"] = t["n_trials"] < designed
    g = t.groupby(["algo", "target", "fs"]).agg(capped_tasks=("capped", "sum"), trials_done=("n_trials", "sum"),
                                                 tasks=("n_trials", "size"))
    g = g[g["capped_tasks"] > 0].join(sc.rename("score"))
    g["rank_in_screen"] = [int((sc < v).sum()) + 1 for v in g["score"]]
    g["fifth_place_score"] = fifth
    g["limit"] = fifth * (1 + cfg["phase4"]["rescreen_margin"])
    g["r50_status"] = np.where(g["score"] <= g["limit"], RESCREENED, UNDER_TUNED)
    out = g.reset_index().sort_values("score").reset_index(drop=True)
    out.to_csv(cfg["paths"]["tables_dir"] / "phase4_rescreen_list.csv", index=False)
    return out


def screen_rank(cfg: dict) -> pd.DataFrame:
    """D-41 ranking with R-50: re-screened configurations are ranked on their full-trial re-screen score.

    Writes phase4_screen_rank.csv and the top-k phase4_finalists.csv.
    """
    sc = _scores(unit_rows(cfg, "screen")).rename("score_screen")
    rank = sc.reset_index()
    rank["source"] = "screen"
    rank["mean_sector_MAE_seed42"] = rank["score_screen"]
    lst = rescreen_list(cfg).set_index(["algo", "target", "fs"])
    rs = unit_rows(cfg, "rescreen")
    rs_sc = _scores(rs) if len(rs) else pd.Series(dtype=float)
    rs_n = rs.groupby(["algo", "target", "fs"]).size() if len(rs) else pd.Series(dtype=int)
    for i, r in rank.iterrows():
        k = (r.algo, r.target, r.fs)
        if k in lst.index:
            rank.loc[i, "r50_status"] = lst.loc[k, "r50_status"]
            if lst.loc[k, "r50_status"] == RESCREENED:
                if rs_n.get(k, 0) < len(cfg["sectors"]):
                    raise SystemExit(f"re-screen of {k} is not complete: run --stage rescreen")
                rank.loc[i, "mean_sector_MAE_seed42"] = rs_sc[k]
                rank.loc[i, "source"] = "re-screen (full trials, R-50)"
    rank = rank.sort_values("mean_sector_MAE_seed42").reset_index(drop=True)
    rank.insert(0, "rank", np.arange(1, len(rank) + 1))
    rank.to_csv(cfg["paths"]["tables_dir"] / "phase4_screen_rank.csv", index=False)
    rank.head(cfg["phase4"]["top_k"]).to_csv(cfg["paths"]["tables_dir"] / "phase4_finalists.csv", index=False)
    print(rank.head(10).to_string())
    return rank


def identity_test(cfg: dict) -> pd.DataFrame:
    """N-2: re-run uncapped screening tasks with ``final_candidate_n_jobs`` workers and one thread per model;
    identical trials, parameters, predictions and metrics -> the worker count can change for the finals."""
    P4 = cfg["phase4"]
    scr = read_tasks(cfg, "screen").set_index("key")
    tasks = [{"level": "identity", "algo": x["algo"], "target": x["target"], "fs": x["fs"], "s": x["s"],
              "seed": cfg["seed"], "fold": x["fold"], "trials": P4["screen_trials"], "timeout": P4["screen_timeout_s"]}
             for x in P4["identity_tasks"]]
    for t in tasks:
        designed = 1 if t["algo"] == "linear" else P4["screen_trials"]
        if scr.loc[task_key(t), "n_trials"] < designed:
            raise SystemExit(f"{task_key(t)} was capped in the screen; pick an uncapped task")
    run_tasks(cfg, "identity", tasks, n_jobs=P4["final_candidate_n_jobs"])
    new = read_tasks(cfg, "identity").set_index("key")
    rows = []
    for t in tasks:
        k = task_key(t)
        a = np.load(stage_dir(cfg, "screen") / "pred" / f"{k}.npz")
        b = np.load(stage_dir(cfg, "identity") / "pred" / f"{k}.npz")
        same_pred = bool(np.array_equal(a["te"], b["te"]) and np.array_equal(a["p"], b["p"]))
        rows.append({"task": k, "trials_screen": int(scr.loc[k, "n_trials"]), "trials_new": int(new.loc[k, "n_trials"]),
                     "same_params": scr.loc[k, "params"] == new.loc[k, "params"], "same_predictions": same_pred,
                     "max_abs_pred_diff": float(np.max(np.abs(a["p"] - b["p"]))),
                     **{f"same_{m}": bool(scr.loc[k, m] == new.loc[k, m]) for m in METRICS4},
                     "time_s_screen_7_workers": float(scr.loc[k, "time_s"]),
                     "time_s_new": float(new.loc[k, "time_s"])})
    out = pd.DataFrame(rows)
    out["identical"] = out[["same_params", "same_predictions"] + [f"same_{m}" for m in METRICS4]].all(axis=1)
    out.to_csv(cfg["paths"]["tables_dir"] / "phase4_identity_test.csv", index=False)
    print(out.to_string())
    return out


def finals_estimate(cfg: dict) -> pd.DataFrame:
    """R-50: finals wall-time estimate (L0: top 5 + references; L1: top 2 + reproduction), 30 trials, no
    binding cap, ``final_n_jobs`` workers; and the per-trial safety cap.

    Per-trial time per (configuration, sector) = mean over outer folds of task time / trials run (it includes
    the refit, so it is conservative). Configurations re-screened with 4 workers use those timings; the others
    use the 7-worker screen timings times the measured 4-vs-7-worker ratio (re-screen vs screen, same tasks).
    """
    P4 = cfg["phase4"]
    scr, rs = read_tasks(cfg, "screen"), read_tasks(cfg, "rescreen")
    for t in (scr, rs):
        t["per_trial_s"] = t["time_s"] / t["n_trials"].clip(lower=1)
    m = scr.merge(rs, on="key", suffixes=("_7", "_4"))
    ratio = float((m["per_trial_s_4"] / m["per_trial_s_7"]).median()) if len(m) else 1.0
    rs_confs = set(zip(rs["algo"], rs["target"], rs["fs"])) if len(rs) else set()
    n_f, n_seed, nj = cfg["cv"]["n_splits"], len(cfg["seeds"]), P4["final_n_jobs"]
    rows = []
    for rank, (a, tg, fs) in enumerate(finalists(cfg), 1):
        for s in cfg["sectors"]:
            src = rs if (a, tg, fs) in rs_confs else scr
            g = src[(src["algo"] == a) & (src["target"] == tg) & (src["fs"] == fs) & (src["sector"] == s)]
            pt = float(g["per_trial_s"].mean()) * (1.0 if src is rs else ratio)
            task_s = pt * (1 if a == "linear" else P4["final_trials"])
            rows.append({"finalist_rank": rank, "algo": a, "target": tg, "fs": fs, "sector": s,
                         "timing_source": "re-screen (4 workers)" if src is rs else f"screen x {ratio:.2f}",
                         "per_trial_s": pt, "task_s_30_trials": task_s,
                         "L0_cpu_h": task_s * n_f * n_seed / 3600,
                         "L1_cpu_h": task_s * n_f * n_seed / 3600 if rank <= P4["robust_top_k"] else 0.0})
    est = pd.DataFrame(rows)
    ref_h = 2 * len(cfg["sectors"]) * n_f * n_seed * float(scr[scr["algo"] == REPRO]["time_s"].mean()) / 3600
    longest = max(float(rs["trial_s_max"].max()) if "trial_s_max" in rs else 0.0, float(scr["per_trial_s"].max()))
    summ = {"ratio_4_vs_7_workers_per_trial": ratio, "L0_wall_h": (est["L0_cpu_h"].sum() + ref_h) / nj,
            "L1_wall_h": (est["L1_cpu_h"].sum() + ref_h / 2) / nj, "longest_trial_s": longest,
            "safety_cap_s": P4["final_cap_factor"] * longest}
    summ["total_wall_h"] = summ["L0_wall_h"] + summ["L1_wall_h"]
    est.to_csv(cfg["paths"]["tables_dir"] / "phase4_finals_estimate.csv", index=False)
    pd.Series(summ).to_csv(cfg["paths"]["tables_dir"] / "phase4_finals_estimate_summary.csv", header=["value"])
    print(est.groupby(["finalist_rank", "algo", "target", "fs"])[["task_s_30_trials", "L0_cpu_h"]].agg(
        {"task_s_30_trials": "max", "L0_cpu_h": "sum"}).round(2).to_string())
    print({k: round(v, 2) for k, v in summ.items()})
    return est


def run_stage(cfg: dict, stage: str) -> None:
    """Run (or resume) a stage; when every task is finished, log results.csv rows (and rank, for the screen).

    Finals (R-50): a task that reached the safety cap is re-run once without a cap (``rerun`` = 1); the
    re-run supersedes it and the hit stays in cap_hits.jsonl.
    """
    level = STAGE_LEVEL[stage]
    tasks = stage_tasks(cfg, stage)
    nj = cfg["phase4"].get("rescreen_n_jobs") if stage == "rescreen" else \
        cfg["phase4"].get("final_n_jobs") if level in ("L0", "L1") else None
    run_tasks(cfg, level, tasks, n_jobs=nj)
    if level in ("L0", "L1"):
        t = read_tasks(cfg, level)
        hit = t[(t["trials_designed"] > 0) & (t["n_trials"] < t["trials_designed"]) & (t["rerun"] == 0)]
        if len(hit):
            byk = {task_key(x): x for x in tasks}
            run_tasks(cfg, level, [byk[k] | {"timeout": None, "trial_cap": None, "rerun": 1} for k in hit["key"]],
                      n_jobs=nj)
    done = set(read_tasks(cfg, level)["key"])
    if all(task_key(t) in done for t in tasks):
        log_results(cfg, level)
        if stage == "screen":                                     # R-50: rank only after the re-screen
            lst = rescreen_list(cfg)
            print(lst.to_string())
            print(f"next: --stage rescreen (re-screens the configurations marked '{RESCREENED}', then ranks)")
        elif stage == "rescreen":
            screen_rank(cfg)


def chain_log(cfg: dict):
    return cfg["paths"]["interim_dir"] / "phase4" / "finals_chain.log"


def finals_chain(cfg: dict) -> None:
    """R-51 / D-48: step 1 L1 (ET + reproduction) -> step 2 L0 finals -> step 3 L1 (rest of the L0-final top 2),
    in one process. Rerunning skips finished tasks (and so finished steps)."""
    clog = chain_log(cfg)
    clog.parent.mkdir(parents=True, exist_ok=True)
    _log(clog, f"CHAIN START (PID {os.getpid()})")
    try:
        for i, st in enumerate(CHAIN, 1):
            _log(clog, f"STEP {i} ({st}, level {STAGE_LEVEL[st]}) start")
            run_stage(cfg, st)
            done = set(read_tasks(cfg, STAGE_LEVEL[st])["key"])
            miss = [task_key(t) for t in stage_tasks(cfg, st) if task_key(t) not in done]
            if miss:
                raise SystemExit(f"step {i} ({st}) has {len(miss)} unfinished tasks")
            if st == "final":
                ranked = final_rank(cfg)
                nxt = step3_configs(ranked, tuple(cfg["phase4"]["l1_first"]), cfg["phase4"]["robust_top_k"])
                _log(clog, f"L0-final ranking: {['-'.join(c) for c in ranked]}; step 3 runs L1 for "
                           f"{['-'.join(c) for c in nxt] or 'nothing (top 2 already in L1)'}")
            _log(clog, f"STEP {i} ({st}) done")
        _log(clog, "CHAIN DONE. Next, in a new session: --stage tables, then CHECKPOINT 4b (R-51)")
    except BaseException as e:
        _log(clog, f"CHAIN STOPPED: {type(e).__name__}: {e}. Rerun --stage finals_chain to resume.")
        raise


def status(cfg: dict, stage: str) -> None:
    """Progress of a stage (or of the R-51 chain) from its task file and logs; safe while it is running.
    Steps 1 and 3 share the L1 task file, so each counts only its own tasks."""
    if stage == "finals_chain":
        for st in CHAIN:
            status(cfg, st)
        if chain_log(cfg).exists():
            print("chain log (last lines):\n" + "\n".join(chain_log(cfg).read_text(encoding="utf-8").splitlines()[-6:]))
        return
    level = STAGE_LEVEL[stage]
    d = stage_dir(cfg, level)
    try:
        tasks = stage_tasks(cfg, stage)
    except SystemExit as e:
        print(f"stage {stage} (level {level}): waiting ({e})")
        return
    t = read_tasks(cfg, level)
    n_done = int(t["key"].isin({task_key(x) for x in tasks}).sum()) if len(t) else 0
    pid = None
    try:
        pid = (d / "RUNNING.lock").read_text().split()[0]
    except (OSError, IndexError):
        pass
    running = pid is not None and _pid_alive(int(pid))
    print(f"stage {stage} (level {level}): {n_done}/{len(tasks)} tasks done ({100 * n_done / len(tasks):.1f} %); "
          f"level {level} process {'RUNNING (PID ' + pid + ')' if running else 'not running'}")
    log = d / "progress.log"
    if log.exists():
        print("\n".join(log.read_text(encoding="utf-8").splitlines()[-3:]))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase4.yaml")
    ap.add_argument("--stage", required=True,
                    choices=["pilot", "screen", "rescreen", "rank", "identity", "estimate", "final", "robust_first",
                             "robust_top2", "finals_chain", "tables", "status"])
    ap.add_argument("--of", default="screen", choices=list(STAGE_LEVEL) + ["finals_chain"],
                    help="stage to report with --stage status")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    if args.stage == "pilot":
        pilot(cfg)
    elif args.stage == "status":
        status(cfg, args.of)
    elif args.stage == "rank":
        rescreen_list(cfg)
        screen_rank(cfg)
    elif args.stage == "identity":
        identity_test(cfg)
    elif args.stage == "estimate":
        finals_estimate(cfg)
    elif args.stage == "finals_chain":
        finals_chain(cfg)
    elif args.stage in STAGE_LEVEL:
        run_stage(cfg, args.stage)
    else:
        from src.evaluation.phase4_tables import write_tables
        write_tables(cfg)


if __name__ == "__main__":
    main()
