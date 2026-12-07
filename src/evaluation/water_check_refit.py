"""R-39 water check after the Phase 3 refit (DECISIONS D-37). Reporting only: no role changes.

For every Phase 3 model (M1-M6) the saved seed-42 model per sector (``models/<name>-v1.0/sector{s}.joblib``,
fitted on the A-22 rows of train + gap + validation) is loaded. Only train / gap / validation rows are read:
the test and dry-down rows are never loaded. The D-27 check is repeated with the PDP averaged over (at most
``pdp_max_rows`` of) the model's own A-22 training rows, plus:

* response per litre, two placements: *window* (PDP rise to the median episode volume / that volume) and
  *pulse* (mean prediction increase when the median-episode volume is added to the most responsive input);
* the R-39 flag "implausible": a pair that cannot be checked (no significant positive measured effect) whose
  response per litre exceeds the largest 95 % CI upper bound measured in any sector at the matching lag;
* the cause analysis for hybrid v2 in S5 (training rows only).

Usage:
    python -m src.evaluation.water_check_refit --config configs/phase3.yaml
"""
from __future__ import annotations

import argparse

import joblib
import numpy as np
import pandas as pd

from src.data.load import feature_sets
from src.evaluation.water_check import input_values, measured, set_input, water_inputs
from src.models.phase2 import assignments, sector_data
from src.models.phase3 import masks
from src.models.zoo import HOURLY, W, W012, W1224, Candidate
from src.utils import load_config, set_seeds

NO_TEST = ["train", "gap", "val"]
LAG_OF = {W: "immediate", W1224: "lag_0_12h", W012: "lag_12_24h", "pulse_last_hour": "immediate"}


def pulse_column(c: Candidate) -> str:
    """The most responsive single input placement (D-37)."""
    feats = set(c.features)
    if HOURLY[-1] in feats:
        return HOURLY[-1]
    if W1224 in feats:
        return W1224
    return W


def bounds(meas: pd.DataFrame, cfg: dict) -> dict[str, float]:
    """Largest 95 % CI upper bound over sectors for each measured lag (train + validation)."""
    m = meas.assign(src=meas["input"].map(cfg["water_check_lag"]))
    return m.groupby("src")["ci95_hi"].max().to_dict()


def status_of(checkable: bool, slope: float, rise: float, thr: float, rel: float, slope_abs: float) -> str:
    """D-27 pass / fail with the D-32 borderline band."""
    if not checkable:
        return "cannot be checked"
    ok = slope > 0 and rise >= thr
    # same rule as phase3_analysis.water_status: a flat slope is borderline only if the model rises at all
    if abs(rise - thr) <= rel * thr or (abs(slope) <= slope_abs and rise > 0):
        return f"borderline ({'pass' if ok else 'fail'})"
    return "pass" if ok else "fail"


def check_model(cfg: dict, m: dict, meas: pd.DataFrame, bnd: dict[str, float]) -> list[dict]:
    """Post-refit PDP check of one Phase 3 model, every sector and water input."""
    feats = feature_sets(cfg)[m["fs"]]
    asg = assignments(cfg)
    mi = meas.set_index(["sector", "input"])
    rows = []
    for s in cfg["sectors"]:
        set_seeds(cfg["seed"])
        c: Candidate = joblib.load(cfg["paths"]["models_dir"] / f"{m['name']}-v1.0" / f"sector{s}.joblib")
        data = sector_data(cfg, s, feats, asg, keep=NO_TEST)
        assert set(data["df"]["split"].unique()) <= set(NO_TEST)
        tr, _ = masks(cfg, data["df"], s, rehearsal=False)
        ti = np.where(tr)[0]
        pi = ti if len(ti) <= cfg["pdp_max_rows"] else \
            np.random.default_rng(cfg["seed"]).choice(ti, cfg["pdp_max_rows"], replace=False)
        Xr, Xf = data["Xraw"].iloc[pi], data["Xff"].iloc[pi]
        inputs, hourly = water_inputs(feats)
        base = c.predict(Xr, Xf)
        pcol = pulse_column(c)
        for inp in inputs:
            mm = mi.loc[(s, inp)]
            vmed = float(mm["median_episode_L"])
            wmax = float(np.nanquantile(input_values(data["Xraw"].iloc[ti], inp, hourly), 0.95))
            grid = np.linspace(0.0, wmax, cfg["pdp_grid_points"])
            xr, xf = Xr.copy(), Xf.copy()
            pdp = []
            for w in grid:
                set_input(xr, inp, w, hourly)
                set_input(xf, inp, w, hourly)
                pdp.append(float(np.mean(c.predict(xr, xf))))
            pdp = np.array(pdp)
            slope = float(np.polyfit(grid, pdp, 1)[0]) if wmax > 0 else 0.0
            vuse = min(vmed, wmax)
            rise = float(np.interp(vuse, grid, pdp) - pdp[0]) if wmax > 0 else 0.0
            window_per_L = rise / vuse if vuse > 0 else 0.0
            # pulse: only for the input that holds the pulse column (the last-hour pulse belongs to the 12-24 h window)
            in_window = (pcol == inp) or (pcol == HOURLY[-1] and inp == W1224)
            pulse_per_L, pulse_bound = np.nan, np.nan
            if in_window and vmed > 0:
                xr2, xf2 = Xr.copy(), Xf.copy()
                xr2[pcol] = xr2[pcol] + vmed
                xf2[pcol] = xf2[pcol] + vmed
                pulse_per_L = float(np.mean(c.predict(xr2, xf2) - base)) / vmed
                pulse_bound = bnd[LAG_OF["pulse_last_hour"]] if pcol == HOURLY[-1] else bnd[LAG_OF[inp]]
            st = status_of(bool(mm["checkable"]), slope, rise, float(mm["threshold_vwc"]) if mm["checkable"] else np.nan,
                           cfg["borderline_rel"], cfg["borderline_slope_abs"])
            wb = bnd[LAG_OF[inp]]
            # R-39 note: the same responses relative to this sector's OWN 95 % CI upper bound (if > 0)
            own = meas.set_index(["sector", "input"])
            own_win = float(mm["ci95_hi"])
            own_pulse = float(own.loc[(s, W), "ci95_hi"]) if pcol == HOURLY[-1] else own_win
            implausible = (not mm["checkable"]) and (window_per_L > wb or (pulse_per_L == pulse_per_L and pulse_per_L > pulse_bound))
            rows.append({"model_id": m["id"], "model": m["name"], "sector": s, "input": inp,
                         "rows_used": len(pi), "w_max_q95_L": wmax, "pdp_slope_per_L": slope,
                         "pdp_rise_median_episode": rise, "threshold_vwc": mm["threshold_vwc"],
                         "measured_ci95": f"[{mm['ci95_lo']:.3f}, {mm['ci95_hi']:.3f}]",
                         "status_post_refit": st,
                         "response_window_per_L": window_per_L, "bound_window_per_L": wb,
                         "pulse_input": pcol if in_window else "", "response_pulse_per_L": pulse_per_L,
                         "bound_pulse_per_L": pulse_bound,
                         "own_sector_bound_window": own_win,
                         "ratio_window_to_own_bound": window_per_L / own_win if own_win > 0 else np.nan,
                         "own_sector_bound_pulse": own_pulse if in_window else np.nan,
                         "ratio_pulse_to_own_bound": (pulse_per_L / own_pulse) if (in_window and own_pulse > 0) else np.nan,
                         "plausibility": ("implausible" if implausible else "within measured range")
                         if not mm["checkable"] else "n/a (checkable)"})
    return rows


def cause_m6_s5(cfg: dict, m: dict) -> pd.DataFrame:
    """D-37 cause analysis on the S5 A-22 training rows (no test rows)."""
    s = 5
    feats = feature_sets(cfg)[m["fs"]]
    c: Candidate = joblib.load(cfg["paths"]["models_dir"] / f"{m['name']}-v1.0" / f"sector{s}.joblib")
    data = sector_data(cfg, s, feats, assignments(cfg), keep=NO_TEST)
    tr, _ = masks(cfg, data["df"], s, rehearsal=False)
    d = data["df"][tr]
    dy = d["target_24h"].to_numpy(float) - d["soil_moisture"].to_numpy(float)
    late = d[HOURLY[12:]].sum(axis=1).to_numpy(float) > 0
    eff = c.water_term(data["Xraw"][tr]) / c.params["a"]          # effective water (weighted litres)
    ok = np.isfinite(dy) & np.isfinite(eff)
    slope = float(np.polyfit(eff[ok], dy[ok], 1)[0])
    a = float(c.params["a"])
    # "of the order of a" (D-37) is operationalised as slope >= 0.5 a
    cause = ("the training rows associate late planned water with a 24-h rise that the event analysis does not show"
             if slope > 0 and slope >= 0.5 * a else "unexplained")
    return pd.DataFrame([{"model": m["name"], "sector": s, "train_rows": int(tr.sum()),
                          "mean_24h_change_with_late_water": float(dy[late].mean()), "n_with_late_water": int(late.sum()),
                          "mean_24h_change_without_late_water": float(dy[~late].mean()), "n_without_late_water": int((~late).sum()),
                          "ols_slope_change_on_effective_water": slope, "model_a": a, "model_T_hours": float(c.tau),
                          "cause": cause}])


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase3.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    meas = measured(cfg)
    bnd = bounds(meas, cfg)
    print("largest measured CI upper bounds:", bnd)
    out = pd.DataFrame([r for m in cfg["phase3_models"] for r in check_model(cfg, m, meas, bnd)])
    T = cfg["paths"]["tables_dir"]
    out.to_csv(T / "phase3_water_check_refit.csv", index=False)
    m6 = next(m for m in cfg["phase3_models"] if m["algo"] == "hybrid_v2")
    cause = cause_m6_s5(cfg, m6)
    cause.to_csv(T / "phase3_m6_s5_cause.csv", index=False)
    print(out[["model_id", "sector", "input", "pdp_slope_per_L", "pdp_rise_median_episode", "status_post_refit",
               "response_window_per_L", "response_pulse_per_L", "plausibility"]].round(4).to_string())
    print(cause.T.to_string())


if __name__ == "__main__":
    main()
