"""R-13 selection score (D-14), computed from the validation rows of reports/results.csv.

Per configuration c and sector s:   skill(c, s) = 1 - MAE(c, s) / MAE(persistence, s)
Selection score(c)                 = unweighted mean of skill(c, s) over the eligible sectors
Tie-break                          = number of sectors with skill > 0
Eligible                           = score > 0
MAE(c, s) is the mean over seeds. The seed std of the score is computed by scoring each seed
separately (deterministic models repeat their single fit).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

KEY = ["model", "target_type", "feature_set", "variant"]


def config_label(r: pd.Series | dict) -> str:
    """Short human-readable name of a configuration."""
    v = "pooled" if r["variant"] == "B_pooled" else "per-sector"
    return f"{r['model']} | {r['target_type']} | {r['feature_set']} | {v}"


def selection_table(rows: pd.DataFrame, persistence_mae: dict[int, float], score_sectors: list[int],
                    seeds: list[int]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (per-configuration summary, per-configuration x sector table)."""
    r = rows.copy()
    r["sector"] = r["sector"].astype(int)
    ps = pd.Series(persistence_mae)
    g = r.groupby(KEY + ["sector"])
    sec = g.agg(MAE_mean=("MAE", "mean"), MAE_std=("MAE", "std"), RMSE=("RMSE", "mean"), R2=("R2", "mean"),
                F1_macro=("F1_macro", "mean"), Accuracy=("Accuracy", "mean"), max_abs_err=("max_abs_err", "mean"),
                bias=("bias", "mean"), n=("n", "first"), n_seeds=("seed", "nunique"),
                fit_time_s=("fit_time_s", "mean"), infer_time_per_sample_s=("infer_time_per_sample_s", "mean")
                ).reset_index()
    sec["MAE_std"] = sec["MAE_std"].fillna(0.0)
    sec["persistence_MAE"] = sec["sector"].map(ps)
    sec["skill"] = 1 - sec["MAE_mean"] / sec["persistence_MAE"]

    # per-seed scores for the error bar
    per_seed = []
    for key, d in r.groupby(KEY):
        for sd in seeds:
            dd = d[d["seed"] == sd]
            if dd.empty:                                   # deterministic model: single fit stands for every seed
                dd = d[d["seed"] == d["seed"].min()]
            m = dd.groupby("sector")["MAE"].mean()
            sk = [1 - m[s] / ps[s] for s in score_sectors if s in m.index]
            per_seed.append(dict(zip(KEY, key)) | {"seed": sd, "score_seed": float(np.mean(sk))})
    per_seed = pd.DataFrame(per_seed).groupby(KEY)["score_seed"].std().rename("score_std").reset_index()

    rows_out = []
    for key, d in sec.groupby(KEY):
        e = d[d["sector"].isin(score_sectors)]
        rec = dict(zip(KEY, key))
        rec |= {"selection_score": float(e["skill"].mean()),
                "n_sectors_skill_gt0": int((e["skill"] > 0).sum()),
                "mean_MAE_score_sectors": float(e["MAE_mean"].mean()),
                "mean_MAE_all_sectors": float(d["MAE_mean"].mean()),
                "fit_time_s": float(d["fit_time_s"].mean()),
                "infer_time_per_sample_s": float(d["infer_time_per_sample_s"].mean()),
                "n_seeds": int(d["n_seeds"].max())}
        for s in sorted(d["sector"]):
            x = d[d["sector"] == s].iloc[0]
            rec[f"MAE_s{s}"] = f"{x['MAE_mean']:.3f} ± {x['MAE_std']:.3f}"
            rec[f"skill_s{s}"] = round(float(x["skill"]), 3)
        rows_out.append(rec)
    summ = pd.DataFrame(rows_out).merge(per_seed, on=KEY, how="left")
    summ["score_std"] = summ["score_std"].fillna(0.0)
    summ["eligible"] = summ["selection_score"] > 0
    summ = summ.sort_values(["selection_score", "n_sectors_skill_gt0"], ascending=[False, False]).reset_index(drop=True)
    summ.insert(0, "rank", np.arange(1, len(summ) + 1))
    summ.insert(1, "configuration", [config_label(x) for _, x in summ.iterrows()])
    return summ, sec
