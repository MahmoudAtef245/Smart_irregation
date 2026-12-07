"""Phase 2: compare algorithms on Track M (validation only; the test set is never loaded).

Stages
    lowdata : R-14 check (training rows, distinct days, events per sector) -> which sectors are tuned
    pilot   : time 2 random Optuna trials per configuration on the largest sector -> Stage-A estimate
    A       : screen. Every algorithm x {level, delta} x F0, per sector, 20 trials, plus the hybrid (R-17)
    B       : finalists. Top 4 Stage-A configurations on F1, F2, F2+EC (per sector) and pooled (F1), 50 trials
    C       : the bounded Stage C of R-24 (run list in configs/phase2.yaml stage_C, DECISIONS D-26)
    tables  : selection tables and figures from the cached task results

Every (configuration, sector) task is cached in data/interim/phase2/<stage>/ so a stage can resume.
Rows are appended to reports/results.csv once per stage (run_id prefix p2A- / p2B-).

Usage:
    python -m src.models.phase2 --config configs/phase2.yaml --stage lowdata
    python -m src.models.phase2 --config configs/phase2.yaml --stage pilot
    python -m src.models.phase2 --config configs/phase2.yaml --stage A
    python -m src.models.phase2 --config configs/phase2.yaml --stage C
"""
from __future__ import annotations

import argparse
import json
import time
from typing import Any

import joblib
import numpy as np
import optuna
import pandas as pd

from src.data.audit import df_to_markdown
from src.data.load import feature_sets, load_events
from src.data.split import load_trackm
from src.evaluation.metrics import regression_and_class_metrics
from src.evaluation.runlog import append_results
from src.models.zoo import DETERMINISTIC, MILP, SM, W, Candidate, suggest
from src.utils import load_config, set_seeds

optuna.logging.set_verbosity(optuna.logging.WARNING)
KEEP_SPLITS = ["train", "gap", "val"]          # test and test_dry are dropped at load time (rule 2, R-15)


# --------------------------------------------------------------------------------------------- data
def assignments(cfg: dict) -> pd.DataFrame:
    return pd.read_csv(cfg["paths"]["splits_dir"] / "trackM_split_assignments.csv", parse_dates=["ts", "target_ts"])


def ff_view(d: pd.DataFrame, cols: list[str], max_hours: float) -> pd.DataFrame:
    """Past-only carry-forward of each column from the last earlier row at most max_hours older (D-19)."""
    out = d[cols].copy()
    ts = d["ts"]
    lim = pd.Timedelta(hours=max_hours)
    for c in cols:
        s = d[c]
        if not s.isna().any():
            continue
        last_ts = ts.where(s.notna()).ffill()
        filled = s.ffill()
        out[c] = s.where(s.notna(), filled.where((ts - last_ts) <= lim))
    return out


def sector_data(cfg: dict, s: int, feats: list[str], asg: pd.DataFrame,
                keep: list[str] | None = None) -> dict[str, Any]:
    """Train / validation views of one sector. Test rows never leave this function unless ``keep`` asks
    for them, which only the single Phase 3 run does (R-32)."""
    d = load_trackm(cfg, s)
    for extra in ("eng", "wtime"):                          # D-20 engineered, D-22 water timing
        p = cfg["paths"]["processed_dir"] / f"trackM_{extra}_sector{s}.csv"
        if any(f not in d.columns for f in feats) and p.exists():
            e = pd.read_csv(p, parse_dates=["ts"])
            d = d.merge(e[[c for c in e.columns if c == "ts" or c not in d.columns]], on="ts", how="left")
    a = asg[asg["sector"] == s][["ts", "split", "pooled_excluded_inseason"]]
    d = d.merge(a, on="ts", how="left")
    d = d[d["split"].isin(keep or KEEP_SPLITS)].sort_values("ts").reset_index(drop=True)
    for k in range(1, 6):
        d[f"sector_{k}"] = float(k == s)
    missing = [f for f in feats if f not in d.columns]
    if missing:
        raise KeyError(f"features missing for sector {s}: {missing}")
    Xff = ff_view(d, feats, cfg["ffill_max_hours"])
    return {"df": d, "Xraw": d[feats], "Xff": Xff, "y": d["target_24h"].to_numpy(float),
            "tr": np.where(d["split"] == "train")[0], "va": np.where(d["split"] == "val")[0]}


def inner_folds(ts: pd.Series, tts: pd.Series, idx: np.ndarray, n_chunks: int, gap: pd.Timedelta) -> list[tuple]:
    """D-15: expanding-window folds inside the training rows with a 24-h gap before each inner validation chunk."""
    idx = idx[np.argsort(ts.iloc[idx].to_numpy())]
    b = np.linspace(0, len(idx), n_chunks + 1).astype(int)
    folds = []
    for k in range(1, n_chunks):
        va = idx[b[k]:b[k + 1]]
        t0 = ts.iloc[va[0]]
        prev = idx[:b[k]]
        tr = prev[((ts.iloc[prev] < t0 - gap) & (tts.iloc[prev] < t0)).to_numpy()]
        if len(tr) and len(va):
            folds.append((tr, va))
    return folds


# --------------------------------------------------------------------------------------------- one task
def water_coeffs(cfg: dict) -> dict[int, float]:
    """Hybrid a per sector: max(0, training-period median effect per litre) (D-18)."""
    p = cfg["paths"]["tables_dir"] / "phase2_water_effect.csv"
    t = pd.read_csv(p)
    t = t[t["period"] == "train"].set_index("sector")["median_effect_per_litre"]
    return {int(s): float(max(0.0, v)) if pd.notna(v) else 0.0 for s, v in t.items()}


def hybrid_terms(cfg: dict, algo: str, sector: int | str) -> dict[str, Any]:
    """Fixed water terms of the hybrids for one sector (D-18, D-24); empty for other algorithms."""
    if algo == "hybrid":
        a_map = water_coeffs(cfg)
        return {"a": float(np.mean(list(a_map.values()))) if sector == "all" else a_map[int(sector)]}
    if algo == "hybrid_wt":
        t = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_water_lags.csv")
        t = t[(t["sector"] == int(sector)) & (t["period"] == "train")].set_index("window")["median_effect_per_litre"]
        lag = {v: k for k, v in cfg["water_check_lag"].items()}           # window -> input
        return {"a_vec": {lag[w]: float(max(0.0, v)) if pd.notna(v) else 0.0 for w, v in t.items()}}
    if algo == "hybrid_v2":
        f = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_response_fit.csv")
        f = f[f["sector"].astype(str) == str(sector)].iloc[0]
        return {"tau": float(f["T_used_hours"])}
    return {}


def fit_predict(c: Candidate, data: dict, tr: np.ndarray, te: np.ndarray) -> np.ndarray:
    c.fit(data["Xraw"].iloc[tr], data["Xff"].iloc[tr], data["y"][tr])
    return c.predict(data["Xraw"].iloc[te], data["Xff"].iloc[te])


def tune(cfg: dict, algo: str, target: str, feats: list[str], data: dict, a: float, trials: int,
         timeout: float, hyb: dict | None = None) -> tuple[dict, int, float]:
    """Optuna TPE on the inner folds of the training rows; returns best params, trials run, best inner MAE."""
    d = data["df"]
    folds = inner_folds(d["ts"], d["target_ts"], data["tr"], cfg["inner_cv"]["n_chunks"],
                        pd.Timedelta(hours=cfg["inner_cv"]["gap_hours"]))

    def objective(trial: optuna.Trial) -> float:
        p = suggest(trial, algo)
        maes = []
        for tr, va in folds:
            c = Candidate(algo, target, p, feats, seed=cfg["seed"], a=a, **{k: v for k, v in (hyb or {}).items() if k != "a"})
            try:
                pr = fit_predict(c, data, tr, va)
            except Exception:                                    # a failing setting is just a bad trial
                return float("inf")
            if not np.all(np.isfinite(pr)):
                return float("inf")
            maes.append(np.mean(np.abs(pr - data["y"][va])))
        return float(np.mean(maes))

    study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=cfg["seed"]))
    study.optimize(objective, n_trials=1 if algo == "linear" else trials, timeout=timeout)
    return dict(study.best_params), len(study.trials), float(study.best_value)


def run_task(cfg: dict, stage: str, algo: str, target: str, fs: str, variant: str, sector: int | str,
             tune_it: bool, trials: int, timeout: float, note: str = "") -> dict:
    """Tune (or use fixed params), refit on train, score on validation over seeds. Cached on disk."""
    cache = cfg["paths"]["interim_dir"] / "phase2" / stage / f"{algo}__{target}__{fs}__{variant}__s{sector}.pkl"
    if cache.exists():
        return joblib.load(cache)
    set_seeds(cfg["seed"])
    if "stage_C" in cfg:                                   # search range of hybrid_v2's a lives in the config
        import src.models.zoo as zoo
        zoo.HYBRID_V2_A_RANGE = tuple(cfg["stage_C"]["hybrid_v2_a_range"])
    feats = feature_sets(cfg)[fs]
    asg = assignments(cfg)
    a_map = water_coeffs(cfg)
    t0 = time.time()
    if variant == "B_pooled":
        data = pooled_data(cfg, feats, asg)
        a = 0.0
    else:
        data = sector_data(cfg, int(sector), feats, asg)
        a = a_map[int(sector)]
    if algo == "hybrid" and variant == "B_pooled":
        a = float(np.mean(list(a_map.values())))
    hyb = {k: v for k, v in hybrid_terms(cfg, algo, sector).items() if k != "a"}
    if algo in ("persistence", "adamo_repro"):
        params, n_trials, best_inner, tuned = {}, 0, np.nan, False
    elif tune_it:
        params, n_trials, best_inner = tune(cfg, algo, target, feats, data, a, trials, timeout, hyb)
        tuned = True
    else:
        params, n_trials, best_inner, tuned = dict(cfg["fixed_params"][algo]), 0, np.nan, False
    seeds = [cfg["seed"]] if algo in DETERMINISTIC else cfg["seeds_eval"]
    rows, preds = [], []
    for seed in seeds:
        c = Candidate(algo, target, params, feats, seed=seed, a=a, adamo_params=cfg["adamo_xgb"], **hyb)
        tf = time.time()
        c.fit(data["Xraw"].iloc[data["tr"]], data["Xff"].iloc[data["tr"]], data["y"][data["tr"]])
        fit_s = time.time() - tf
        ti = time.time()
        pr = c.predict(data["Xraw"].iloc[data["va"]], data["Xff"].iloc[data["va"]])
        inf_s = (time.time() - ti) / max(1, len(data["va"]))
        dv = data["df"].iloc[data["va"]]
        for s in sorted(dv["sector"].unique()):
            m = (dv["sector"] == s).to_numpy()
            mt = regression_and_class_metrics(data["y"][data["va"]][m], pr[m], cfg["thresholds"][int(s)])
            rows.append({"stage": stage, "model": algo, "target_type": target, "feature_set": fs, "variant": variant,
                         "sector": int(s), "seed": seed, "eval": "val", "subset": "in_season",
                         "tuned": tuned, "n_trials": n_trials, "best_inner_MAE": best_inner,
                         "params": json.dumps(params), "hybrid_a": a if algo == "hybrid" else
                         (params.get("a", np.nan) if algo == "hybrid_v2" else np.nan),
                         "hybrid_terms": json.dumps(hyb) if hyb else "", "note": note,
                         "fit_time_s": fit_s, "infer_time_per_sample_s": inf_s} | mt)
        preds.append(pd.DataFrame({"ts": dv["ts"].to_numpy(), "sector": dv["sector"].to_numpy(), "seed": seed,
                                   "y": data["y"][data["va"]], "pred": pr}))
    out = {"rows": rows, "preds": pd.concat(preds, ignore_index=True), "params": params,
           "wall_s": time.time() - t0, "key": (algo, target, fs, variant, sector)}
    cache.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(out, cache)
    return out


def pooled_data(cfg: dict, feats: list[str], asg: pd.DataFrame) -> dict[str, Any]:
    """Variant B: all sectors stacked, sector one-hot added; R-12 in-season exclusion on training rows."""
    parts = [sector_data(cfg, s, feats, asg) for s in cfg["sectors"]]
    df = pd.concat([p["df"] for p in parts], ignore_index=True)
    Xraw = pd.concat([p["Xraw"] for p in parts], ignore_index=True)
    Xff = pd.concat([p["Xff"] for p in parts], ignore_index=True)
    order = np.argsort(df["ts"].to_numpy(), kind="stable")
    df, Xraw, Xff = df.iloc[order].reset_index(drop=True), Xraw.iloc[order].reset_index(drop=True), \
        Xff.iloc[order].reset_index(drop=True)
    tr = np.where((df["split"] == "train") & ~df["pooled_excluded_inseason"].astype(bool))[0]
    va = np.where(df["split"] == "val")[0]
    return {"df": df, "Xraw": Xraw, "Xff": Xff, "y": df["target_24h"].to_numpy(float), "tr": tr, "va": va}


# --------------------------------------------------------------------------------------------- R-14
def low_data_check(cfg: dict) -> pd.DataFrame:
    """Training rows, distinct calendar days and irrigation events per sector; decide tuning (R-14)."""
    asg = assignments(cfg)
    ev = pd.read_csv(cfg["paths"]["tables_dir"] / "phase1_events_per_split.csv")
    rows = []
    for s in cfg["sectors"]:
        t = asg[(asg["sector"] == s) & (asg["split"] == "train")]
        e = ev[(ev["sector"] == s) & (ev["split"] == "train")].iloc[0]
        days = t["ts"].dt.normalize().nunique()
        rows.append({"sector": s, "train_rows": len(t), "first": t["ts"].min(), "last": t["ts"].max(),
                     "distinct_calendar_days": int(days),
                     "events_seen_by_rows": int(e["events_seen_by_rows"]),
                     "events_in_time_window": int(e["events_in_time_window"]),
                     "rows_with_water_to_gt0": int(e["rows_with_water_to_gt0"]),
                     "tuned": bool(days >= cfg["low_data_min_days"]),
                     "in_selection_score": bool(days >= cfg["low_data_min_days"])})
    t = pd.DataFrame(rows)
    P = cfg["paths"]
    t.to_csv(P["tables_dir"] / "phase2_low_data_check.csv", index=False)
    md = ["# R-14 low-data check (training split, Track M)\n",
          f"Rule fixed before any Phase-2 result: a sector with fewer than {cfg['low_data_min_days']} distinct "
          "calendar days of training data is not tuned (fixed conservative hyperparameters from configs/phase2.yaml "
          "`fixed_params`), stays in every table and is left out of the selection score.\n",
          df_to_markdown(t), ""]
    (P["tables_dir"] / "phase2_low_data_check.md").write_text("\n".join(md), encoding="utf-8")
    print(t.to_string())
    return t


def tuned_sectors(cfg: dict) -> dict[int, bool]:
    t = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_low_data_check.csv")
    return {int(r.sector): bool(r.tuned) for r in t.itertuples()}


# --------------------------------------------------------------------------------------------- configs
def stage_a_configs(cfg: dict) -> list[tuple[str, str]]:
    cf = [(a, t) for a in cfg["algorithms"] for t in cfg["stage_A"]["targets"]]
    return cf + [("hybrid", "delta")]


def pilot(cfg: dict) -> pd.DataFrame:
    """Time 2 random-sampler trials per Stage-A configuration on the largest sector -> wall-time estimate."""
    fs = cfg["stage_A"]["feature_set"]
    feats = feature_sets(cfg)[fs]
    asg = assignments(cfg)
    sizes = {s: int(((asg["sector"] == s) & (asg["split"] == "train")).sum()) for s in cfg["sectors"]}
    big = max(sizes, key=sizes.get)
    data = sector_data(cfg, big, feats, asg)
    a = water_coeffs(cfg)[big]
    d = data["df"]
    folds = inner_folds(d["ts"], d["target_ts"], data["tr"], cfg["inner_cv"]["n_chunks"],
                        pd.Timedelta(hours=cfg["inner_cv"]["gap_hours"]))
    rows = []
    for algo, target in stage_a_configs(cfg):
        study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=cfg["seed"]))
        times = []
        for _ in range(2):
            tr_ = study.ask()
            p = suggest(tr_, algo)
            t0 = time.time()
            for f_tr, f_va in folds:
                fit_predict(Candidate(algo, target, p, feats, seed=cfg["seed"], a=a), data, f_tr, f_va)
            times.append(time.time() - t0)
            study.tell(tr_, 0.0)
        t0 = time.time()
        fit_predict(Candidate(algo, target, p, feats, seed=cfg["seed"], a=a), data, data["tr"], data["va"])
        refit = time.time() - t0
        rows.append({"algo": algo, "target": target, "trial_s": float(np.mean(times)), "refit_s": refit})
    t = pd.DataFrame(rows)
    scale = sum(sizes.values()) / sizes[big]          # linear in rows (SVR is super-linear: smaller sectors cost less)
    trials = cfg["stage_A"]["trials"]
    nseed = len(cfg["seeds_eval"])
    t["cpu_s_all_sectors"] = [(r.trial_s * (1 if r.algo == "linear" else trials)
                               + r.refit_s * (1 if r.algo in DETERMINISTIC else nseed)) * scale for r in t.itertuples()]
    cpu = t["cpu_s_all_sectors"].sum()
    wall = cpu / (cfg["n_jobs"] * 0.75)
    t.to_csv(cfg["paths"]["tables_dir"] / "phase2_stageA_pilot_timing.csv", index=False)
    print(t.round(2).to_string())
    print(f"largest sector {big} ({sizes[big]} rows); row scale {scale:.2f}; "
          f"CPU {cpu / 60:.1f} min; estimated wall time with {cfg['n_jobs']} workers at 75 % efficiency: "
          f"{wall / 60:.1f} min")
    return t


def run_stage(cfg: dict, stage: str, tasks: list[dict]) -> list[dict]:
    """Run tasks in parallel processes (cached); append all rows to results.csv."""
    from joblib import Parallel, delayed
    t0 = time.time()
    outs = Parallel(n_jobs=cfg["n_jobs"], verbose=5)(delayed(run_task)(cfg, stage, **t) for t in tasks)
    print(f"stage {stage}: {len(tasks)} tasks in {(time.time() - t0) / 60:.1f} min")
    rows = [r for o in outs for r in o["rows"]]
    res = pd.DataFrame(rows)
    res.insert(0, "run_id", [f"p2{stage}-{r.model}-{r.target_type}-{r.feature_set}-{r.variant}-s{r.sector}-seed{r.seed}"
                             for r in res.itertuples()])
    res["level"] = f"P2-{stage}"
    res["track"] = "M"
    res["split"] = "optionC"
    append_results(cfg["paths"]["results_csv"], res.to_dict("records"), cfg["config_file"])
    preds = pd.concat([o["preds"].assign(model=o["key"][0], target_type=o["key"][1], feature_set=o["key"][2],
                                         variant=o["key"][3]) for o in outs], ignore_index=True)
    preds.to_csv(cfg["paths"]["interim_dir"] / f"phase2_stage{stage}_val_predictions.csv", index=False)
    return outs


def stage_a(cfg: dict) -> None:
    tuned = tuned_sectors(cfg)
    fs = cfg["stage_A"]["feature_set"]
    sA = cfg["stage_A"]
    tasks = [{"algo": a, "target": t, "fs": fs, "variant": "A_per_sector", "sector": s, "tune_it": tuned[s],
              "trials": sA["trials"], "timeout": sA["timeout_s"]}
             for a, t in stage_a_configs(cfg) for s in cfg["sectors"]]
    tasks += [{"algo": a, "target": "level", "fs": fs, "variant": "A_per_sector", "sector": s, "tune_it": False,
               "trials": 0, "timeout": 0} for a in ("persistence", "adamo_repro") for s in cfg["sectors"]]
    # biggest tasks first for better load balance
    order = {"svr": 0, "mlp": 1, "rf": 2, "et": 3, "poly_ridge": 4}
    tasks.sort(key=lambda t: (order.get(t["algo"], 9), -int(t["sector"] in (4, 5))))
    run_stage(cfg, "A", tasks)


def stage_c(cfg: dict) -> None:
    """R-24 bounded Stage C (D-26): the fixed run list of configs/phase2.yaml, per sector."""
    tuned = tuned_sectors(cfg)
    sC = cfg["stage_C"]
    tasks = [{"algo": a, "target": t, "fs": fs, "variant": "A_per_sector", "sector": s, "tune_it": tuned[s],
              "trials": int(n), "timeout": sC["timeout_s"], "note": label}
             for a, t, fs, n, label in sC["runs"] for s in cfg["sectors"]]
    order = {"mlp_ts": 0, "xgb": 1, "xgb_mono": 2}
    tasks.sort(key=lambda x: (order.get(x["algo"], 9), -x["trials"], -int(x["sector"] in (4, 5))))
    run_stage(cfg, "C", tasks)


# --------------------------------------------------------------------------------------------- selection
def stage_rows(cfg: dict, stages: list[str]) -> pd.DataFrame:
    """Validation rows of the given stages from results.csv (latest run of each run_id)."""
    res = pd.read_csv(cfg["paths"]["results_csv"], low_memory=False)
    res = res[res["level"].isin([f"P2-{s}" for s in stages])]
    return res.drop_duplicates("run_id", keep="last")


def persistence_mae(rows: pd.DataFrame) -> dict[int, float]:
    p = rows[rows["model"] == "persistence"].groupby("sector")["MAE"].mean()
    return {int(s): float(v) for s, v in p.items()}


def score(cfg: dict, rows: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    from src.evaluation.selection import selection_table
    tuned = tuned_sectors(cfg)
    return selection_table(rows, persistence_mae(rows), [s for s in cfg["sectors"] if tuned[s]], cfg["seeds_eval"])


def top_configs(cfg: dict) -> list[tuple[str, str]]:
    """Top-k Stage-A (algorithm, target) by selection score; references excluded."""
    summ, _ = score(cfg, stage_rows(cfg, ["A"]))
    summ = summ[~summ["model"].isin(["persistence", "adamo_repro"])]
    return [(r.model, r.target_type) for r in summ.head(cfg["stage_B"]["top_k"]).itertuples()]


def stage_b(cfg: dict) -> None:
    tuned = tuned_sectors(cfg)
    sB = cfg["stage_B"]
    top = top_configs(cfg)
    print("Stage B finalists:", top)
    tasks = []
    for algo, target in top:
        for fs in sB["feature_sets"]:
            tasks += [{"algo": algo, "target": target, "fs": fs, "variant": "A_per_sector", "sector": s,
                       "tune_it": tuned[s], "trials": sB["trials"], "timeout": sB["timeout_s"]} for s in cfg["sectors"]]
        tasks.append({"algo": algo, "target": target, "fs": sB["pooled_feature_set"], "variant": "B_pooled",
                      "sector": "all", "tune_it": True, "trials": sB["trials"], "timeout": sB["timeout_s"]})
    tasks.sort(key=lambda t: (t["variant"] != "B_pooled", t["algo"] not in ("rf", "mlp", "svr")))
    run_stage(cfg, "B", tasks)


# --------------------------------------------------------------------------------------------- water response
def water_response(cfg: dict, keys: list[tuple]) -> pd.DataFrame:
    """D-17: PDP slope of predicted moisture on W vs the R-20 event estimate, per configuration and sector."""
    from src.models.zoo import Candidate
    we = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_water_effect.csv")
    we = we[we["period"] == "trainval"].set_index("sector")
    asg = assignments(cfg)
    a_map = water_coeffs(cfg)
    rows = []
    for algo, target, fs, variant, stage in keys:
        feats = feature_sets(cfg)[fs]
        cache = cfg["paths"]["interim_dir"] / "phase2" / stage
        datasets = {"all": pooled_data(cfg, feats, asg)} if variant == "B_pooled" else \
            {s: sector_data(cfg, s, feats, asg) for s in cfg["sectors"]}
        for key, data in datasets.items():
            sec_list = cfg["sectors"] if key == "all" else [key]
            params = joblib.load(cache / f"{algo}__{target}__{fs}__{variant}__s{key}.pkl")["params"]
            a = float(np.mean(list(a_map.values()))) if key == "all" else a_map[key]
            c = Candidate(algo, target, params, feats, seed=cfg["seed"], a=a, adamo_params=cfg["adamo_xgb"])
            c.fit(data["Xraw"].iloc[data["tr"]], data["Xff"].iloc[data["tr"]], data["y"][data["tr"]])
            for s in sec_list:
                dfv = data["df"].iloc[data["va"]]
                vi = data["va"][(dfv["sector"] == s).to_numpy()]
                ti = data["tr"][(data["df"].iloc[data["tr"]]["sector"] == s).to_numpy()]
                if len(vi) > cfg["pdp_max_rows"]:
                    vi = np.random.default_rng(cfg["seed"]).choice(vi, cfg["pdp_max_rows"], replace=False)
                wmax = float(np.nanquantile(data["Xraw"].iloc[ti][W], 0.95))
                grid = np.linspace(0.0, wmax, cfg["pdp_grid_points"])
                xr, xf = data["Xraw"].iloc[vi].copy(), data["Xff"].iloc[vi].copy()
                pdp = []
                for w in grid:
                    xr[W] = w
                    xf[W] = w
                    pdp.append(float(np.mean(c.predict(xr, xf))))
                pdp = np.array(pdp)
                slope = float(np.polyfit(grid, pdp, 1)[0]) if wmax > 0 else 0.0
                vmed = float(we.loc[s, "median_litres"])
                rise_vmed = float(np.interp(min(vmed, wmax), grid, pdp) - pdp[0])
                est = float(we.loc[s, "median_effect_per_litre"])
                flat = (slope <= 0) or (rise_vmed < cfg["water_effect"]["flat_threshold_vwc"])
                rows.append({"model": algo, "target_type": target, "feature_set": fs, "variant": variant,
                             "stage": stage, "sector": s, "w_max_q95_L": wmax, "pdp_at_0": pdp[0], "pdp_at_max": pdp[-1],
                             "min_step": float(np.min(np.diff(pdp))), "model_slope_per_L": slope,
                             "event_estimate_per_L": est, "event_ci95": f"[{we.loc[s, 'ci95_lo']:.3f}, {we.loc[s, 'ci95_hi']:.3f}]",
                             "slope_ratio": slope / est if est != 0 else np.nan,
                             "median_episode_L": vmed, "pdp_rise_over_median_episode": rise_vmed,
                             "flag": "not usable for irrigation decisions" if flat else "ok"})
    return pd.DataFrame(rows)



# --------------------------------------------------------------------------------------------- tables / figures
FS_NAME = {"F0": "F0", "F1": "F1", "F2_eng": "F2", "F2+EC_eng": "F2+EC", "F0_wt": "F0_wt", "F1_wt": "F1_wt",
           "F0_h": "F0_h"}
_NOT_DEPLOYABLE = "no (ec, ph, soil temp 0-7 cm)"
DEPLOYABLE = {"F0": _NOT_DEPLOYABLE, "F1": _NOT_DEPLOYABLE, "F2_eng": "yes", "F2+EC_eng": "yes, if an EC probe is added",
              "F0_wt": _NOT_DEPLOYABLE, "F1_wt": _NOT_DEPLOYABLE, "F0_h": _NOT_DEPLOYABLE}


def comparison(cfg: dict, stages: list[str]) -> pd.DataFrame:
    rows = stage_rows(cfg, stages)
    rows["stage"] = rows["level"].str.replace("P2-", "", regex=False)
    summ, sec = score(cfg, rows)
    st = rows.groupby(["model", "target_type", "feature_set", "variant"])["stage"].first().reset_index()
    summ = summ.merge(st, on=["model", "target_type", "feature_set", "variant"], how="left")
    sec2 = sec.groupby(["model", "target_type", "feature_set", "variant"])[
        ["RMSE", "R2", "F1_macro", "Accuracy", "max_abs_err", "bias"]].mean().reset_index()
    summ = summ.merge(sec2, on=["model", "target_type", "feature_set", "variant"], how="left")
    summ["milp_embeddable"] = [MILP[m][0] for m in summ["model"]]
    summ["milp_how"] = [MILP[m][1] for m in summ["model"]]
    summ["deployable"] = [DEPLOYABLE[f] for f in summ["feature_set"]]
    summ["feature_set"] = summ["feature_set"].map(FS_NAME)
    summ["configuration"] = [c.replace("F2+EC_eng", "F2+EC").replace("F2_eng", "F2") for c in summ["configuration"]]
    return summ, sec


def bar_figure(cfg: dict, summ: pd.DataFrame, name: str, title: str) -> None:
    from src.viz import style
    import matplotlib.pyplot as plt
    style.apply_style()
    d = summ.iloc[::-1]
    col = {"yes": style.CATEGORICAL[0], "approx.": style.CATEGORICAL[3], "no": style.CATEGORICAL[1]}
    fig, ax = plt.subplots(figsize=(8.5, 0.24 * len(d) + 1.6))
    ax.set_axisbelow(True)
    y = np.arange(len(d))
    lo = -0.7                                                  # axis floor; clipped bars carry their value
    v = d["selection_score"].to_numpy(float)
    ax.barh(y, np.maximum(v, lo), xerr=np.where(v < lo, 0, d["score_std"]),
            color=[col[m] for m in d["milp_embeddable"]],
            height=0.7, error_kw={"ecolor": style.INK_2, "elinewidth": 0.8, "capsize": 2})
    for yi, vi in zip(y, v):
        if vi < lo:
            ax.text(lo + 0.01, yi, f"{vi:.2f} (clipped)", va="center", ha="left", fontsize=7, color="white")
    ax.set_xlim(lo, max(0.15, float(np.nanmax(v + d["score_std"].to_numpy(float))) + 0.05))
    ax.set_yticks(y)
    ax.set_yticklabels(d["configuration"], fontsize=7)
    ax.axvline(0, color=style.INK, lw=0.8)
    ax.set_xlabel("Selection score = mean over sectors of (1 − MAE / MAE persistence), validation\n"
                  "higher is better; 0 = persistence; error bar = std over 5 seeds")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=col[k], label=f"MILP-embeddable: {k}") for k in col], loc="lower left",
              bbox_to_anchor=(0, 1.0), ncol=3, fontsize=8, frameon=False)
    ax.set_title(title, loc="left", fontsize=10, pad=24)
    fig.tight_layout()
    style.save(fig, cfg["paths"]["figures_dir"] / name, dpi=cfg["figure_dpi"], pdf=True)


def heatmap_figure(cfg: dict, summ: pd.DataFrame, sec: pd.DataFrame, name: str, title: str) -> None:
    from src.viz import style
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
    style.apply_style()
    cmap = LinearSegmentedColormap.from_list("div", [style.CLASS_COLORS["Danger"], "#f0f0f0",
                                                     style.CLASS_COLORS["Saturation"]])
    S = cfg["sectors"]
    sk = np.array([[float(r[f"skill_s{s}"]) for s in S] for _, r in summ.iterrows()])
    mae = np.array([[float(str(r[f"MAE_s{s}"]).split(" ")[0]) for s in S] for _, r in summ.iterrows()])
    fig, ax = plt.subplots(figsize=(7.5, 0.24 * len(summ) + 1.8))
    im = ax.imshow(np.clip(sk, -1, 1), cmap=cmap, norm=TwoSlopeNorm(0, -1, 1), aspect="auto")
    for i in range(sk.shape[0]):
        for j in range(sk.shape[1]):
            ax.text(j, i, f"{mae[i, j]:.2f}", ha="center", va="center", fontsize=6, color=style.INK)
    ax.set_xticks(range(len(S)))
    ax.set_xticklabels([f"Sector {s}" for s in S])
    ax.set_yticks(range(len(summ)))
    ax.set_yticklabels(summ["configuration"], fontsize=7)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("Skill = 1 − MAE / MAE persistence (clipped to ±1)")
    ax.set_title(title, loc="left", fontsize=10)
    ax.grid(False)
    fig.tight_layout()
    style.save(fig, cfg["paths"]["figures_dir"] / name, dpi=cfg["figure_dpi"], pdf=True)


COLS = ["rank", "configuration", "stage", "selection_score", "score_std", "n_sectors_skill_gt0",
        "mean_MAE_all_sectors", "MAE_s1", "MAE_s2", "MAE_s3", "MAE_s4", "MAE_s5", "RMSE", "R2", "F1_macro",
        "Accuracy", "max_abs_err", "bias", "fit_time_s", "infer_time_per_sample_s", "milp_embeddable",
        "deployable", "eligible"]


def fmt(summ: pd.DataFrame, extra: list[str] | None = None) -> pd.DataFrame:
    d = summ[COLS + (extra or [])].copy()
    for c in ["selection_score", "score_std", "mean_MAE_all_sectors", "RMSE", "R2", "F1_macro", "Accuracy",
              "max_abs_err", "bias"]:
        d[c] = d[c].astype(float).round(3)
    d["fit_time_s"] = d["fit_time_s"].astype(float).round(3)
    d["infer_time_per_sample_s"] = d["infer_time_per_sample_s"].map(lambda v: f"{v:.1e}")
    return d


def tables(cfg: dict, stages: list[str]) -> None:
    P = cfg["paths"]
    tag = "".join(stages)
    summ, sec = comparison(cfg, stages)
    sec.to_csv(P["tables_dir"] / f"phase2_stage{tag}_sector_metrics.csv", index=False)
    if stages == ["A"]:
        d = fmt(summ)
        d.to_csv(P["tables_dir"] / "phase2_stageA_scores.csv", index=False)
        md = ["# Phase 2 Stage A screen (F0, per sector, 20 trials; validation only)\n",
              "Selection score (R-13, D-14) = unweighted mean over the 5 sectors of skill = 1 − MAE / MAE "
              "persistence, validation split. ± = std of the score over 5 seeds (deterministic models: 0). "
              "MAE in % VWC, mean ± std over seeds. Secondary metrics are unweighted means over sectors. "
              "All sectors passed the R-14 low-data check and are in the score.\n",
              df_to_markdown(d), ""]
        (P["tables_dir"] / "phase2_stageA_scores.md").write_text("\n".join(md), encoding="utf-8")
        bar_figure(cfg, summ, "phase2_stageA_score_bar", "Stage A screen: selection score on validation (F0, per sector)")
        heatmap_figure(cfg, summ, sec, "phase2_stageA_heatmap",
                       "Stage A: validation MAE (% VWC, numbers) and skill vs persistence (colour)")
        print(d.head(40).to_string())
        return
    # A + B: full comparison, water response, the three selections
    keysB = summ[summ["stage"] == "B"][["model", "target_type", "feature_set", "variant"]]
    fs_inv = {v: k for k, v in FS_NAME.items()}
    keys = [(r.model, r.target_type, fs_inv[r.feature_set], r.variant, "B") for r in keysB.itertuples()]
    top = top_configs(cfg)
    keys += [(a, t, "F0", "A_per_sector", "A") for a, t in top]
    keys += [("adamo_repro", "level", "F0", "A_per_sector", "A"), ("xgb_mono", "level", "F0", "A_per_sector", "A"),
             ("persistence", "level", "F0", "A_per_sector", "A")]
    keys = list(dict.fromkeys(keys))
    wr = water_response(cfg, keys)
    wr["feature_set"] = wr["feature_set"].map(FS_NAME)
    wr.to_csv(P["tables_dir"] / "phase2_water_response.csv", index=False)
    agg = wr.groupby(["model", "target_type", "feature_set", "variant"]).apply(
        lambda g: pd.Series({
            "water_response_ratio_by_sector": " / ".join(f"{x:.2f}" for x in g.sort_values("sector")["slope_ratio"]),
            "water_flag_sectors": ", ".join(str(s) for s in g[g["flag"] != "ok"]["sector"]) or "none"}),
        include_groups=False).reset_index()
    summ = summ.merge(agg, on=["model", "target_type", "feature_set", "variant"], how="left")
    summ["water_usable"] = np.where(summ["water_flag_sectors"].isna(), "not checked",
                                    np.where(summ["water_flag_sectors"] == "none", "yes",
                                             "flat/negative in S" + summ["water_flag_sectors"].fillna("")))
    d = fmt(summ, ["water_response_ratio_by_sector", "water_usable"])
    d.to_csv(P["tables_dir"] / "phase2_comparison.csv", index=False)
    md = ["# Phase 2 comparison (Stage A screen + Stage B finalists; validation only)\n",
          "Selection score (R-13) = unweighted mean over sectors of 1 − MAE / MAE persistence (validation). "
          "± = seed std. MAE in % VWC. Water response (R-20, D-17): per-sector ratio of the model's PDP slope "
          "to the event estimate (train + validation episodes), S1/S2/S3/S4/S5. 'flat/negative' = slope ≤ 0 or "
          "PDP rise over the median episode volume < 0.5 % VWC. Pooled (variant B) rows: training excludes "
          "every sector's validation and test windows ± 24 h (R-12).\n",
          df_to_markdown(d), ""]
    (P["tables_dir"] / "phase2_comparison.md").write_text("\n".join(md), encoding="utf-8")
    bar_figure(cfg, summ, "phase2_score_bar", "Phase 2: selection score on validation, all configurations")
    heatmap_figure(cfg, summ, sec, "phase2_heatmap",
                   "Phase 2: validation MAE (% VWC, numbers) and skill vs persistence (colour)")
    print(d.to_string())


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    ap.add_argument("--stage", choices=["lowdata", "pilot", "A", "B", "C", "tablesA", "tables"], required=True)
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    if args.stage == "lowdata":
        low_data_check(cfg)
    elif args.stage == "pilot":
        pilot(cfg)
    elif args.stage == "A":
        stage_a(cfg)
        tables(cfg, ["A"])
    elif args.stage == "B":
        stage_b(cfg)
        tables(cfg, ["A", "B"])
    elif args.stage == "C":
        stage_c(cfg)
    elif args.stage == "tablesA":
        tables(cfg, ["A"])
    else:
        tables(cfg, ["A", "B"])


if __name__ == "__main__":
    main()
