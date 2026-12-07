"""Phase 4: candidates vs the Adamo reproduction under the paper's own protocol (Track R), nested CV.

Reviewer decisions R-42 ... R-47; design DECISIONS D-39 ... D-44.

    Track R   published preprocessed files, published row-window target, published volumes
    outer CV  StratifiedGroupKFold(5, shuffle, seed) on 3-day groups, seeds 42-46 (identical to Phase 1 L0)
    inner CV  StratifiedGroupKFold(3, shuffle, seed) inside each outer training fold (R-43)
    L1        the same with every training set purged (Phase 1 purge_train)

Stages (each cached in data/interim/phase4/):
    python -m src.models.phase4 --config configs/phase4.yaml --stage pilot    # timing only -> time estimate
    python -m src.models.phase4 --config configs/phase4.yaml --stage screen   # 66 configs, seed 42, 10 trials
    python -m src.models.phase4 --config configs/phase4.yaml --stage final    # top 5, 5 seeds, 30 trials (L0)
    python -m src.models.phase4 --config configs/phase4.yaml --stage robust   # finalists + reproduction under L1
    python -m src.models.phase4 --config configs/phase4.yaml --stage tables
No Phase 3 file and no test_log row is read or written.
"""
from __future__ import annotations

import argparse
import copy
import time
import warnings
from typing import Any

import joblib
import numpy as np
import optuna
import pandas as pd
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
            e.to_csv(cache, index=False)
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
         timeout: float, purge: bool) -> tuple[dict, int]:
    """Optuna TPE on the inner folds of one outer training fold (R-43)."""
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
    study.optimize(objective, n_trials=1 if algo == "linear" else trials, timeout=timeout)
    return dict(study.best_params), len(study.trials)


def run_unit(cfg: dict, level: str, algo: str, target: str, fs: str, s: int, seed: int,
             trials: int, timeout: float) -> dict:
    """One (configuration, sector, seed): nested CV over the 5 outer folds. Cached on disk."""
    cache = cfg["paths"]["interim_dir"] / "phase4" / level / f"{algo}__{target}__{fs}__s{s}__seed{seed}.pkl"
    if cache.exists():
        return joblib.load(cache)
    set_seeds(seed)
    purge = level == "L1"
    data = track_r_data(cfg, s, fs)
    th = cfg["thresholds"][s]
    oof = np.full(len(data["y"]), np.nan)
    folds, t0 = [], time.time()
    for k, (tr, te) in enumerate(outer_folds(cfg, data, seed, purge)):
        if algo == REPRO:                                   # Phase 1 model, unchanged (D-39)
            m = make_adamo(cfg, data["feats"], seed)
            m.fit(data["Xraw"].iloc[tr], data["y"][tr])
            p, params, n_tr = m.predict(data["Xraw"].iloc[te]), {}, 0
        elif algo == PERSIST:
            p, params, n_tr = data["df"]["soil_moisture"].to_numpy(float)[te], {}, 0
        else:
            params, n_tr = tune(cfg, algo, target, data, tr, s, seed, trials, timeout, purge)
            p = fit_predict(make_candidate(cfg, algo, target, params, data["feats"], seed, s), data, tr, te)
        oof[te] = p
        folds.append({"fold": k, "train_rows": len(tr), "test_rows": len(te), "n_trials": n_tr, "params": params}
                     | regression_and_class_metrics(data["y"][te], p, th))
    out = {"level": level, "algo": algo, "target": target, "fs": fs, "sector": s, "seed": seed,
           "folds": folds, "oof": oof, "time_s": time.time() - t0}
    cache.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(out, cache)
    return out


def seed_row(u: dict) -> dict:
    """R-22 seed-level CV mean: mean of the 5 outer-fold scores."""
    f = pd.DataFrame(u["folds"])
    return {"level": u["level"], "algo": u["algo"], "target": u["target"], "fs": u["fs"], "sector": u["sector"],
            "seed": u["seed"], **{m: float(f[m].mean()) for m in METRICS4},
            "n_trials_mean": float(f["n_trials"].mean()), "time_s": u["time_s"]}


def run_units(cfg: dict, units: list[dict]) -> pd.DataFrame:
    """Run units in parallel (each model single-threaded), log one results.csv row per unit."""
    from joblib import Parallel, delayed
    t0 = time.time()
    outs = Parallel(n_jobs=cfg["n_jobs"], verbose=5)(delayed(run_unit)(cfg, **u) for u in units)
    print(f"{len(units)} units in {(time.time() - t0) / 60:.1f} min")
    res = pd.DataFrame([seed_row(u) for u in outs])
    log = res.rename(columns={"algo": "model", "target": "target_type", "fs": "feature_set",
                              "n_trials_mean": "n_trials", "time_s": "fit_time_s"})
    lvl = {"screen": "P4-screen", "L0": "P4-L0", "L1": "P4-L1"}
    log["run_id"] = [f"p4-{r.level}-{r.model}-{r.target_type}-{r.feature_set}-s{r.sector}-seed{r.seed}"
                     for r in log.itertuples()]
    log["level"] = log["level"].map(lvl)
    log["track"] = "R"
    log["split"] = np.where(log["level"] == "P4-L1", "purged_sgkf_3day_nested", "paper_sgkf_3day_nested")
    log["eval"] = "cv_seed_mean"
    log["subset"] = "all"
    log["variant"] = "A_per_sector"
    append_results(cfg["paths"]["results_csv"], log.to_dict("records"), cfg["config_file"])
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


def stage_screen(cfg: dict) -> None:
    P4 = cfg["phase4"]
    units = [{"level": "screen", "algo": a, "target": t, "fs": fs, "s": s, "seed": cfg["seed"],
              "trials": P4["screen_trials"], "timeout": P4["screen_timeout_s"]}
             for a, t, fs in configurations(cfg) for s in cfg["sectors"]]
    units += [{"level": "screen", "algo": a, "target": "level", "fs": "F0", "s": s, "seed": cfg["seed"],
               "trials": 0, "timeout": 0} for a in (REPRO, PERSIST) for s in cfg["sectors"]]   # references
    res = run_units(cfg, units)
    res = res[~res["algo"].isin([REPRO, PERSIST])]
    rank = (res.groupby(["algo", "target", "fs"])["MAE"].mean().rename("mean_sector_MAE_seed42")
            .reset_index().sort_values("mean_sector_MAE_seed42").reset_index(drop=True))
    rank.insert(0, "rank", np.arange(1, len(rank) + 1))
    rank.to_csv(cfg["paths"]["tables_dir"] / "phase4_screen_rank.csv", index=False)
    rank.head(P4["top_k"]).to_csv(cfg["paths"]["tables_dir"] / "phase4_finalists.csv", index=False)
    print(rank.head(10).to_string())


def stage_final(cfg: dict, level: str) -> None:
    P4 = cfg["phase4"]
    refs = [(REPRO, "level", "F0"), (PERSIST, "level", "F0")]
    units = [{"level": level, "algo": a, "target": t, "fs": fs, "s": s, "seed": seed,
              "trials": P4["final_trials"], "timeout": P4["final_timeout_s"]}
             for a, t, fs in finalists(cfg) + refs for s in cfg["sectors"] for seed in cfg["seeds"]]
    run_units(cfg, units)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase4.yaml")
    ap.add_argument("--stage", required=True, choices=["pilot", "screen", "final", "robust", "tables"])
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    if args.stage == "pilot":
        pilot(cfg)
    elif args.stage == "screen":
        stage_screen(cfg)
    elif args.stage == "final":
        stage_final(cfg, "L0")
    elif args.stage == "robust":
        stage_final(cfg, "L1")
    else:
        from src.evaluation.phase4_tables import write_tables
        write_tables(cfg)


if __name__ == "__main__":
    main()
