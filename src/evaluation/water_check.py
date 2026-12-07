"""R-25 water check (DECISIONS D-27) for every configuration of Stages A, B and C.

For each configuration and sector the model is refitted on the training split (seed 42, its tuned
parameters from the stage cache) and a partial-dependence curve is drawn for each water input:
    single-total models : water_vol_to_24h
    C1 models           : water_vol_0_12h and water_vol_12_24h
    hybrid_v2           : the same two windows, each set by spreading the window total evenly over its 12 hours
A (sector, input) pair is checkable when the measured train + validation effect at the matching lag
(configs/phase2.yaml ``water_check_lag``) has a bootstrap 95 % CI lower bound > 0; otherwise it is
"cannot be checked". A checkable pair passes when the PDP slope is > 0 and the PDP rise from 0 L to the
sector's median episode volume is >= min(0.5 % VWC, half the measured median effect x that volume).
A configuration passes when no pair fails and at least one pair passes.

Usage:
    python -m src.evaluation.water_check --config configs/phase2.yaml
"""
from __future__ import annotations

import argparse
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.data.load import feature_sets
from src.models.phase2 import assignments, hybrid_terms, pooled_data, sector_data, stage_rows
from src.models.zoo import HOURLY, W, W012, W1224, Candidate
from src.utils import load_config, set_seeds

KEY = ["model", "target_type", "feature_set", "variant", "stage"]
WINDOW_HOURS = {W012: HOURLY[:12], W1224: HOURLY[12:], W: HOURLY}


def measured(cfg: dict) -> pd.DataFrame:
    """Per (sector, input): measured train + validation effect, CI, checkability, median episode litres."""
    r20 = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_water_effect.csv")
    r20 = r20[r20["period"] == "trainval"].set_index("sector")
    lags = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_water_lags.csv")
    lags = lags[lags["period"] == "trainval"].set_index(["sector", "window"])
    rows = []
    for s in cfg["sectors"]:
        for inp, src in cfg["water_check_lag"].items():
            if src == "immediate":
                e, lo, hi = r20.loc[s, ["median_effect_per_litre", "ci95_lo", "ci95_hi"]]
            else:
                e, lo, hi = lags.loc[(s, src), ["median_effect_per_litre", "ci95_lo", "ci95_hi"]]
            vmed = float(r20.loc[s, "median_litres"])
            thr = min(cfg["water_effect"]["flat_threshold_vwc"], 0.5 * float(e) * vmed) if lo > 0 else np.nan
            rows.append({"sector": s, "input": inp, "measured_at": src, "effect_per_L": float(e),
                         "ci95_lo": float(lo), "ci95_hi": float(hi), "checkable": bool(lo > 0),
                         "median_episode_L": vmed, "threshold_vwc": thr})
    return pd.DataFrame(rows)


def water_inputs(feats: list[str]) -> tuple[list[str], bool]:
    """(inputs to check, hourly mode)."""
    if W012 in feats:
        return [W012, W1224], False
    if HOURLY[0] in feats:
        return [W012, W1224], True
    return [W], False


def set_input(x: pd.DataFrame, inp: str, w: float, hourly: bool) -> None:
    if hourly:
        for h in WINDOW_HOURS[inp]:
            x[h] = w / len(WINDOW_HOURS[inp])
    else:
        x[inp] = w


def input_values(X: pd.DataFrame, inp: str, hourly: bool) -> pd.Series:
    return X[WINDOW_HOURS[inp]].sum(axis=1) if hourly else X[inp]


def check_config(cfg: dict, key: tuple, meas: pd.DataFrame) -> list[dict]:
    """PDP of every water input of one configuration, per sector, and the pair status."""
    set_seeds(cfg["seed"])
    algo, target, fs, variant, stage = key
    feats = feature_sets(cfg)[fs]
    asg = assignments(cfg)
    cache = cfg["paths"]["interim_dir"] / "phase2" / stage
    datasets = {"all": pooled_data(cfg, feats, asg)} if variant == "B_pooled" else \
        {s: sector_data(cfg, s, feats, asg) for s in cfg["sectors"]}
    inputs, hourly = water_inputs(feats)
    m = meas.set_index(["sector", "input"])
    rows = []
    for k, data in datasets.items():
        params = joblib.load(cache / f"{algo}__{target}__{fs}__{variant}__s{k}.pkl")["params"]
        hyb = hybrid_terms(cfg, algo, k)
        c = Candidate(algo, target, params, feats, seed=cfg["seed"], adamo_params=cfg["adamo_xgb"],
                      **({"a": hyb["a"]} if "a" in hyb else {}), **{q: v for q, v in hyb.items() if q != "a"})
        c.fit(data["Xraw"].iloc[data["tr"]], data["Xff"].iloc[data["tr"]], data["y"][data["tr"]])
        for s in (cfg["sectors"] if k == "all" else [k]):
            dfv = data["df"].iloc[data["va"]]
            vi = data["va"][(dfv["sector"] == s).to_numpy()]
            ti = data["tr"][(data["df"].iloc[data["tr"]]["sector"] == s).to_numpy()]
            if len(vi) > cfg["pdp_max_rows"]:
                vi = np.random.default_rng(cfg["seed"]).choice(vi, cfg["pdp_max_rows"], replace=False)
            for inp in inputs:
                wmax = float(np.nanquantile(input_values(data["Xraw"].iloc[ti], inp, hourly), 0.95))
                grid = np.linspace(0.0, wmax, cfg["pdp_grid_points"])
                xr, xf = data["Xraw"].iloc[vi].copy(), data["Xff"].iloc[vi].copy()
                pdp = []
                for w in grid:
                    set_input(xr, inp, w, hourly)
                    set_input(xf, inp, w, hourly)
                    pdp.append(float(np.mean(c.predict(xr, xf))))
                pdp = np.array(pdp)
                slope = float(np.polyfit(grid, pdp, 1)[0]) if wmax > 0 else 0.0
                mm = m.loc[(s, inp)]
                vmed = float(mm["median_episode_L"])
                rise = float(np.interp(min(vmed, wmax), grid, pdp) - pdp[0]) if wmax > 0 else 0.0
                if not mm["checkable"]:
                    status = "cannot be checked"
                elif slope > 0 and rise >= mm["threshold_vwc"]:
                    status = "pass"
                else:
                    status = "fail"
                rows.append(dict(zip(KEY, key)) | {
                    "sector": s, "input": inp, "w_max_q95_L": wmax, "pdp_slope_per_L": slope,
                    "pdp_rise_median_episode": rise, "measured_effect_per_L": float(mm["effect_per_L"]),
                    "measured_ci95": f"[{mm['ci95_lo']:.3f}, {mm['ci95_hi']:.3f}]",
                    "threshold_vwc": mm["threshold_vwc"], "slope_ratio": slope / mm["effect_per_L"]
                    if mm["effect_per_L"] != 0 else np.nan, "status": status})
    return rows


def summarise(long: pd.DataFrame) -> pd.DataFrame:
    """One row per configuration: pass / fail and the status per sector."""
    out = []
    for key, g in long.groupby(KEY):
        st = g["status"]
        n_pass, n_fail = int((st == "pass").sum()), int((st == "fail").sum())
        verdict = "pass" if n_fail == 0 and n_pass > 0 else ("fail" if n_fail else "cannot be checked")
        per = []
        for s, gs in g.groupby("sector"):
            per.append(f"S{s}: " + ", ".join(
                f"{'' if len(gs) == 1 else ('0-12h ' if i == W012 else '12-24h ')}{x}"
                for i, x in zip(gs["input"], gs["status"])))
        out.append(dict(zip(KEY, key)) | {"water_check": verdict, "n_pass": n_pass, "n_fail": n_fail,
                                          "fail_sectors": ", ".join(f"S{s}" for s in sorted(g[st == "fail"]["sector"].unique())),
                                          "by_sector": "; ".join(per)})
    return pd.DataFrame(out)


def configs_to_check(cfg: dict) -> list[tuple]:
    rows = stage_rows(cfg, ["A", "B", "C"])
    rows["stage"] = rows["level"].str.replace("P2-", "", regex=False)
    rows = rows[~rows["model"].isin(list(cfg["superseded"]))]
    keys = rows[KEY].drop_duplicates()
    return [tuple(r) for r in keys.itertuples(index=False)]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    from joblib import Parallel, delayed
    meas = measured(cfg)
    keys = configs_to_check(cfg)
    print(f"{len(keys)} configurations")
    out = Parallel(n_jobs=cfg["n_jobs"], verbose=5)(delayed(check_config)(cfg, k, meas) for k in keys)
    long = pd.DataFrame([r for o in out for r in o])
    P = cfg["paths"]
    meas.to_csv(P["tables_dir"] / "phase2_water_checkable.csv", index=False)
    long.to_csv(P["tables_dir"] / "phase2_water_check_long.csv", index=False)
    summ = summarise(long)
    summ.to_csv(P["tables_dir"] / "phase2_water_check.csv", index=False)
    print(meas.to_string())
    print(summ.drop(columns="by_sector").to_string())


if __name__ == "__main__":
    main()
