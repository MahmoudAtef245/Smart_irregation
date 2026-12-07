"""Phase 3: the single final test run (R-28 ... R-32; DECISIONS D-30).

For every frozen model of configs/phase3.yaml and every sector: refit on train + validation (A-22 rule:
t < cut2 - 24 h and target time < cut2) with the frozen Phase 2 hyperparameters, predict the in-season
test and the dry-down test once, and save in the same run:
    data/processed/phase3_test_predictions.csv      every prediction (sector, ts, model, test set, seed, y_true, y_pred)
    data/processed/phase3_permutation_importance.csv
    data/processed/phase3_shap_<id>.csv             tree models (M3, M4)
    data/processed/phase3_sensitivity.csv           the paper's Fig. 6 scenarios
    models/<name>-v1.0/                             fitted per-sector models (seed 42), feature list, config
and append the per-sector metrics to reports/test_log.csv with phase_tag ``phase3``. The guard refuses a
second run. Every later metric, CI, test and figure is computed from the saved files only.

``--rehearsal`` runs the identical code with train -> validation instead (no test rows are loaded, nothing
is logged, no model is saved; outputs go to data/interim/phase3_rehearsal/). It exists to test the code
before the one real run.

Usage:
    python -m src.models.phase3 --config configs/phase3.yaml --rehearsal
    python -m src.models.phase3 --config configs/phase3.yaml
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.data.load import feature_sets
from src.evaluation.metrics import regression_and_class_metrics
from src.evaluation.runlog import append_test_log, test_already_logged
from src.models.phase2 import assignments, hybrid_terms, sector_data
from src.models.zoo import DETERMINISTIC, HOURLY, HYBRIDS, SM, W, W012, W1224, Candidate
from src.utils import load_config, set_seeds

ALL_SPLITS = ["train", "gap", "val", "test", "test_dry"]


def seeds_for(cfg: dict, algo: str) -> list[int]:
    """D-30: 5 seeds for the stochastic models, seed 42 otherwise."""
    return [cfg["seed"]] if (algo in DETERMINISTIC or algo in HYBRIDS) else list(cfg["seeds_eval"])


def frozen_params(cfg: dict, m: dict, s: int) -> dict:
    if m["algo"] == "persistence":
        return {}
    p = cfg["paths"]["interim_dir"] / "phase2" / m["stage"] / f"{m['algo']}__{m['target']}__{m['fs']}__A_per_sector__s{s}.pkl"
    return dict(joblib.load(p)["params"])


def masks(cfg: dict, d: pd.DataFrame, s: int, rehearsal: bool) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Training rows and evaluation sets. Real run: A-22 rule -> test, test_dry. Rehearsal: train -> val."""
    if rehearsal:
        return (d["split"] == "train").to_numpy(), {"val": (d["split"] == "val").to_numpy()}
    meta = json.loads((cfg["paths"]["splits_dir"] / "trackM_split.json").read_text(encoding="utf-8"))
    cut2 = pd.Timestamp(meta[str(s)]["cut2"])
    gap = pd.Timedelta(hours=cfg["split"]["gap_hours"])
    tr = (d["split"].isin(["train", "gap", "val"]) & (d["ts"] < cut2 - gap) & (d["target_ts"] < cut2)).to_numpy()
    return tr, {k: (d["split"] == k).to_numpy() for k in ("test", "test_dry")}


def permutation_importance(c: Candidate, Xr: pd.DataFrame, Xf: pd.DataFrame, y: np.ndarray, repeats: int,
                           seed: int) -> list[dict]:
    """MAE increase when one input column is shuffled (in both the raw and the carried-forward view)."""
    rng = np.random.default_rng(seed)
    base = float(np.mean(np.abs(c.predict(Xr, Xf) - y)))
    out = []
    for f in c.features:
        inc = []
        for _ in range(repeats):
            perm = rng.permutation(len(Xr))
            xr, xf = Xr.copy(), Xf.copy()
            xr[f] = Xr[f].to_numpy()[perm]
            xf[f] = Xf[f].to_numpy()[perm]
            inc.append(float(np.mean(np.abs(c.predict(xr, xf) - y))) - base)
        out.append({"feature": f, "mae_increase_mean": float(np.mean(inc)), "mae_increase_std": float(np.std(inc)),
                    "base_MAE": base})
    return out


def shap_values(c: Candidate, Xr: pd.DataFrame, max_rows: int, seed: int) -> pd.DataFrame:
    """TreeExplainer SHAP of the model's own output (Δ for Δ models, level otherwise)."""
    import shap
    X = Xr[c.features]
    if len(X) > max_rows:
        X = X.iloc[np.sort(np.random.default_rng(seed).choice(len(X), max_rows, replace=False))]
    sv = shap.TreeExplainer(c.model).shap_values(X)
    vals = pd.DataFrame(sv, columns=[f"shap__{f}" for f in c.features], index=X.index)
    return pd.concat([X.add_prefix("x__"), vals], axis=1)


def sensitivity(c: Candidate, Xr: pd.DataFrame, Xf: pd.DataFrame, minutes: list[int], rate: float) -> list[dict]:
    """Paper Fig. 6: predicted moisture change for an added irrigation pulse of m minutes (D-30)."""
    base = c.predict(Xr, Xf)
    feats = set(c.features)
    if W012 in feats:
        places = {"first hour (0-12 h window)": [W012], "last hour (12-24 h window)": [W1224]}
    elif HOURLY[0] in feats:
        places = {"first hour (0-12 h window)": [HOURLY[0]], "last hour (12-24 h window)": [HOURLY[-1]]}
    else:
        places = {"24-h total": [W]}
    out = []
    for m in minutes:
        dw = m * rate
        for pl, cols in places.items():
            xr, xf = Xr.copy(), Xf.copy()
            for col in cols:
                xr[col] = xr[col] + dw
                xf[col] = xf[col] + dw
            dp = c.predict(xr, xf) - base
            out += [{"minutes": m, "litres": dw, "placement": pl, "delta_pred": float(v)} for v in dp]
    return out


def save_model_dir(cfg: dict, m: dict, fitted: dict[int, Candidate], params: dict[int, dict],
                   hyb: dict[int, dict]) -> Path:
    """models/<name>-v1.0/: per-sector model (seed 42), feature list, frozen params, config copy."""
    d = cfg["paths"]["models_dir"] / f"{m['name']}-v1.0"
    d.mkdir(parents=True, exist_ok=True)
    for s, c in fitted.items():
        joblib.dump(c, d / f"sector{s}.joblib")
    feats = fitted[next(iter(fitted))].features
    (d / "features.json").write_text(json.dumps({"features": feats, "target": m["target"],
                                                 "prediction": "moisture at t + 24 h (% VWC)"}, indent=2), encoding="utf-8")
    (d / "params.json").write_text(json.dumps({str(s): {"params": params[s], "fixed_terms": hyb[s]} for s in params},
                                              indent=2, default=float), encoding="utf-8")
    for f in ("configs/phase3.yaml", "configs/phase2.yaml", "configs/phase1.yaml", "configs/features.yaml"):
        shutil.copy(f, d / Path(f).name)
    return d


def run(cfg: dict, rehearsal: bool) -> None:
    P = cfg["paths"]
    tag = cfg["phase3_tag"]
    if not rehearsal and test_already_logged(P["test_log_csv"], tag):
        sys.exit(f"Refusing: a '{tag}' test evaluation is already in {P['test_log_csv']}. R-32 allows one.")
    out_dir = P["interim_dir"] / "phase3_rehearsal" if rehearsal else P["processed_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    keep = ["train", "gap", "val"] if rehearsal else ALL_SPLITS
    asg = assignments(cfg)
    t0 = time.time()
    preds, perm, sens, log_rows = [], [], [], []
    shap_out: dict[str, list[pd.DataFrame]] = {}
    for m in cfg["phase3_models"]:
        feats = feature_sets(cfg)[m["fs"]]
        fitted, params_s, hyb_s = {}, {}, {}
        for s in cfg["sectors"]:
            set_seeds(cfg["seed"])
            data = sector_data(cfg, s, feats, asg, keep=keep)
            d = data["df"]
            tr, evals = masks(cfg, d, s, rehearsal)
            params = frozen_params(cfg, m, s)
            hyb = hybrid_terms(cfg, m["algo"], s)
            params_s[s], hyb_s[s] = params, hyb
            tri = np.where(tr)[0]
            for seed in seeds_for(cfg, m["algo"]):
                c = Candidate(m["algo"], m["target"], params, feats, seed=seed, adamo_params=cfg["adamo_xgb"],
                              **({"a": hyb["a"]} if "a" in hyb else {}), **{k: v for k, v in hyb.items() if k != "a"})
                c.fit(data["Xraw"].iloc[tri], data["Xff"].iloc[tri], data["y"][tri])
                if seed == cfg["seed"]:
                    fitted[s] = c
                for split, sel in evals.items():
                    ei = np.where(sel)[0]
                    if len(ei) == 0:
                        continue
                    yp = c.predict(data["Xraw"].iloc[ei], data["Xff"].iloc[ei])
                    yt = data["y"][ei]
                    preds.append(pd.DataFrame({
                        "sector": s, "ts": d["ts"].iloc[ei].to_numpy(), "target_ts": d["target_ts"].iloc[ei].to_numpy(),
                        "model_id": m["id"], "model": m["name"], "test_set": split, "seed": seed,
                        "y_true": yt, "y_pred": yp, "y_t": d[SM].iloc[ei].to_numpy()}))
                    mt = regression_and_class_metrics(yt, yp, cfg["thresholds"][s])
                    log_rows.append({"phase_tag": tag, "model": m["name"], "model_id": m["id"], "role": m["role"],
                                     "algo": m["algo"], "target_type": m["target"], "track": "M",
                                     "feature_set": m["fs"], "test_set": split, "sector": s, "seed": seed,
                                     "train_rows": int(tr.sum()), "params": json.dumps(params)} | mt)
            # extras on the first (in-season) evaluation set, seed-42 model (D-30)
            c = fitted[s]
            first = next(iter(evals))
            ei = np.where(evals[first])[0]
            if m["algo"] != "persistence" and len(ei):
                Xr, Xf, y = data["Xraw"].iloc[ei], data["Xff"].iloc[ei], data["y"][ei]
                perm += [{"model_id": m["id"], "model": m["name"], "sector": s, "eval_set": first} | r
                         for r in permutation_importance(c, Xr, Xf, y, cfg["permutation"]["repeats"], cfg["seed"])]
                sens += [{"model_id": m["id"], "model": m["name"], "sector": s} | r
                         for r in sensitivity(c, Xr, Xf, cfg["sensitivity_minutes"], cfg["flow_rate"][s])]
                if m["algo"] in ("lgbm_mono", "xgb_mono"):
                    shap_out.setdefault(m["id"], []).append(
                        shap_values(c, Xr, cfg["shap_max_rows"], cfg["seed"]).assign(sector=s))
        if not rehearsal:
            save_model_dir(cfg, m, fitted, params_s, hyb_s)
        print(f"{m['id']} {m['name']}: done ({time.time() - t0:.0f} s)")
    name = "phase3_test_predictions.csv" if not rehearsal else "rehearsal_predictions.csv"
    pd.concat(preds, ignore_index=True).to_csv(out_dir / name, index=False)
    pd.DataFrame(perm).to_csv(out_dir / "phase3_permutation_importance.csv", index=False)
    pd.DataFrame(sens).to_csv(out_dir / "phase3_sensitivity.csv", index=False)
    for mid, parts in shap_out.items():
        pd.concat(parts).to_csv(out_dir / f"phase3_shap_{mid}.csv", index=False)
    if not rehearsal:
        append_test_log(P["test_log_csv"], log_rows, cfg["config_file"])
    print(f"Phase 3 {'rehearsal' if rehearsal else 'TEST RUN'} finished in {time.time() - t0:.0f} s; "
          f"{len(log_rows)} metric rows {'(not logged)' if rehearsal else 'appended to test_log.csv'}.")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase3.yaml")
    ap.add_argument("--rehearsal", action="store_true", help="train -> validation; no test rows, no logging")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    run(cfg, args.rehearsal)


if __name__ == "__main__":
    main()
