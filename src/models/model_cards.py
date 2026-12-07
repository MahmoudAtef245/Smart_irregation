"""Model cards for the Phase 3 models (CLAUDE.md Phase 3; R-33), written into models/<name>-v1.0/model_card.md.

Every number is read from a generated table or from the saved model files (coefficients):
    reports/tables/phase3_metrics_by_sector.csv   test metrics (single Phase 3 run)
    reports/tables/phase2_stageABC_sector_metrics.csv  validation metrics (Phase 2)
    reports/tables/phase3_water_status.csv        water check per sector (D-27, borderline per D-32)
    reports/test_log.csv                          training rows per sector
Loading a saved model to read its coefficients does not predict anything.

Usage:
    python -m src.models.model_cards --config configs/phase3.yaml
"""
from __future__ import annotations

import argparse
from datetime import date

import joblib
import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.models.phase2 import FS_NAME
from src.utils import load_config

TEXT = {
    "M1": {
        "intended": "Forecast of soil moisture 24 h ahead (% VWC) per greenhouse sector, as a statistical reference for "
                    "monitoring and for checking other models. Selected as the overall winner and best MILP-embeddable "
                    "model on validation (D-21, D-29).",
        "out": "**Deciding irrigation amounts.** Its weight on the planned water is exactly zero in every sector, so an "
               "optimiser would see no benefit from irrigating. Not for open fields, other crops or other probes "
               "without retraining. Not for the post-season dry-down.",
        "what": "A lasso on the 24-h change Δ = y(t + 24 h) − y(t), returned as y(t) + Δ̂. **In S3, S4 and S5 every "
                "coefficient is zero: the model is persistence plus a constant drift** (the intercepts below). In S1 "
                "and S2 it keeps a negative weight on the current moisture (mean reversion) and, in S1, small weather "
                "terms.",
    },
    "M2": {
        "intended": "The same forecast using only inputs an AquaGuard node can supply (F2: moisture, air temperature, "
                    "humidity, rain, pressure and wind forecasts, radiation, soil temperature, clock, controller water "
                    "and past-only engineered features). Best deployable model on validation (D-21).",
        "out": "**Deciding irrigation amounts**: it fails the water check in S1, S3 and S4 (validation). Open fields, "
               "other crops or probes without retraining; the dry-down period.",
        "what": "A lasso on Δ with the deployable F2 inputs. In S4 and S5 all coefficients are zero (persistence plus "
                "drift). The refit on train + validation gives S3 a positive weight on the planned water; the water "
                "check was done on the training-split fit (D-27).",
    },
    "M3": {
        "intended": "A 24-h moisture forecast whose response to the planned water is positive and of a plausible size "
                    "where this can be checked (S1, S3, S4): the best decision-usable model (R-25, D-29). Candidate for "
                    "the MILP of the paper, after further validation.",
        "out": "Use without a persistence fallback: it was **not better than persistence** on validation or test. "
               "Decisions in S2 and S5, where its water response cannot be checked. Timing of irrigation within the "
               "day: it sees only the 24-h total. Dry-down period.",
        "what": "LightGBM on Δ with a monotone (+1) constraint on the planned 24-h water, F0 inputs.",
    },
    "M4": {
        "intended": "**Adamo-type XGBoost, tuned, with our water-timing input: the strongest version of the paper's "
                    "method we could build** (R-30). Reference for the comparison with the paper's method (verdict (a)).",
        "out": "Production use: it is clearly worse than persistence on validation and test. Dry-down period.",
        "what": "XGBoost on the moisture level with monotone (+1) constraints on planned water in 0–12 h and 12–24 h, "
                "F0 inputs otherwise, tuned with the Stage-A budget (20 trials).",
    },
    "M5": {
        "intended": "Naive baseline: the moisture in 24 h equals the moisture now. The floor every model must beat.",
        "out": "Any decision: it ignores the planned water by construction.",
        "what": "ŷ(t + 24 h) = y(t). No parameters.",
    },
    "M6": {
        "intended": "**Reported, no role (R-31).** Shows the physics-guided approach on test data: y(t) + a · Σ_k wh_k · "
                    "exp(−(23.5 − k)/T) + g(other inputs), with the response shape T measured from irrigation events.",
        "out": "It holds no selection role and cannot replace one (R-31). Not better than persistence. Dry-down period.",
        "what": "Hybrid v2 (D-24): a and g tuned on the training inner folds; T from the training-period response curve.",
    },
}


def coef_table(name: str, sectors: list[int]) -> pd.DataFrame | None:
    """Standardised coefficients of the saved linear models (non-zero only) and the intercept (drift)."""
    rows = []
    for s in sectors:
        c = joblib.load(f"models/{name}-v1.0/sector{s}.joblib")
        if c.algo not in ("lasso", "ridge", "linear"):
            return None
        est = c.model[-1]
        nz = [(f, float(v)) for f, v in zip(c.features, est.coef_) if abs(v) > 1e-9]
        rows.append({"sector": s, "alpha": round(float(c.params["alpha"]), 3),
                     "intercept = drift when all weights are 0 (% VWC per 24 h)": round(float(est.intercept_), 3),
                     "non-zero standardised weights": "; ".join(f"{f} {v:+.3f}" for f, v in nz) or "none (persistence + drift)",
                     "weight on planned water": round(float(dict(zip(c.features, est.coef_)).get("water_vol_to_24h", 0.0)), 3) + 0.0})
    return pd.DataFrame(rows)


def card(cfg: dict, m: dict, test: pd.DataFrame, val: pd.DataFrame, ws: pd.DataFrame, tl: pd.DataFrame) -> str:
    S = cfg["sectors"]
    t = TEXT[m["id"]]
    tm = test[test["model_id"] == m["id"]]
    cols = ["MAE", "MAE_seed_std", "RMSE", "R2", "MAPE_pct", "max_abs_err", "bias", "F1_macro", "Accuracy", "n"]
    ti = tm[tm["test_set"] == "test"].set_index("sector")[cols].round(3).reset_index()
    td = tm[tm["test_set"] == "test_dry"].set_index("sector")[["MAE", "RMSE", "bias", "n"]].round(3).reset_index()
    fsn = FS_NAME.get(m["fs"], m["fs"])
    algo = "persistence" if m["algo"] == "persistence" else m["algo"]
    v = val[(val["model"] == algo) & (val["target_type"] == m["target"]) & (val["feature_set"] == m["fs"])
            & (val["variant"] == "A_per_sector")]
    vv = v.set_index("sector")[["MAE_mean", "MAE_std", "skill"]].round(3).reset_index() if len(v) else None
    w = ws[ws["model_id"] == m["id"]]
    wtab = w.assign(input=w["input"].str.replace("water_vol_", "", regex=False))[
        ["sector", "input", "status", "pdp_slope_per_L", "pdp_rise_median_episode", "threshold_vwc", "measured_ci95"]].round(4)
    wtab[["pdp_slope_per_L", "pdp_rise_median_episode"]] = wtab[["pdp_slope_per_L", "pdp_rise_median_episode"]] + 0.0
    rows = tl[(tl["phase_tag"] == cfg["phase3_tag"]) & (tl["model_id"] == m["id"]) & (tl["test_set"] == "test")]
    trows = rows.groupby("sector")["train_rows"].first().astype(int).to_dict()
    ov = test[(test["model_id"] == m["id"]) & (test["test_set"] == "test")]["MAE"].mean()
    ovp = test[(test["model_id"] == cfg["persistence_id"]) & (test["test_set"] == "test")]["MAE"].mean()
    ct = coef_table(m["name"], S) if m["algo"] in ("lasso", "ridge") else None
    out = [f"# Model card: {m['name']} v1.0\n",
           "| Field | Value |", "|---|---|",
           f"| Name | `{m['name']}` ({m['id']}) |", "| Version | 1.0 |", f"| Date | {date.today().isoformat()} |",
           f"| Role (frozen, R-30/R-31) | {m['role']} |",
           f"| Algorithm / target / inputs | `{m['algo']}` / {m['target']} / {fsn} ({len(cfg_features(cfg, m))} inputs, `features.json`) |",
           "| Output | Soil moisture at t + 24 h (% VWC), one model per sector |",
           f"| Files | `sector1.joblib` … `sector5.joblib` (fitted `Candidate`, seed 42, imputer and scaler inside), "
           "`features.json`, `params.json`, config copies |", "",
           "## What it is\n", t["what"], "",
           "## Intended use\n", t["intended"], "",
           "## Out-of-scope use\n", t["out"], "",
           "## Training data\n",
           "Track M (corrected data: true 24-h target, fault rule, S5 flow rate 0.4 L/min, pH/EC error codes as missing; "
           "R-01), Arnesano greenhouse trial, 2025. Refitted for Phase 3 on train + validation of each sector with "
           "the frozen Phase 2 hyperparameters, rows with t < cut2 − 24 h and target time < cut2 (A-22). Training rows "
           f"per sector: {', '.join(f'S{s} {n}' for s, n in trows.items())}.", "",
           "## Evaluation data\n",
           "In-season test set (option-C split, last 15 % of each sector's season after a 24-h gap; R-03) and the "
           "post-season dry-down set (robustness only, R-15). Evaluated once, in the single Phase 3 run "
           "(phase_tag `phase3`, `reports/test_log.csv`).", "",
           "## Metrics\n",
           f"**In-season test** (unweighted mean MAE over sectors {ov:.3f} % VWC; persistence {ovp:.3f}) "
           "[phase3_metrics_by_sector]:\n", df_to_markdown(ti), ""]
    if vv is not None:
        out += ["**Validation** (Phase 2; skill = 1 − MAE / MAE persistence) [phase2_stageABC_sector_metrics]:\n",
                df_to_markdown(vv), ""]
    out += ["**Dry-down test** (robustness only):\n", df_to_markdown(td), ""]
    if ct is not None:
        out += ["## Coefficients of the saved models\n", df_to_markdown(ct), ""]
    out += ["## Water check (R-25, D-27; borderline per D-32) [phase3_water_status]\n",
            "Validation-period check of the training-split fit. *cannot be checked* = no significant measured effect "
            "at that lag in that sector.\n", df_to_markdown(wtab) if len(wtab) else "Not checked.", "",
            "## Limitations\n",
            "- One greenhouse, one season (2025), five sectors with very different data volumes (S3: 396 training rows).\n"
            "- Greenhouse data in Apulia, Italy: not validated for open fields in Egypt, other soils, crops or probes.\n"
            "- The target is a single probe reading with 1 % VWC resolution; S1–S3 readings are sparse in time.\n"
            + ("- It ignores the planned water, so it cannot rank irrigation options.\n"
               "- On the dry-down, where moisture changes little, it is far better than the trained models in most "
               "sectors, but not in S5 (dry-down table above and `phase3_metrics_by_sector`).\n"
               if m["id"] == cfg["persistence_id"] else
               f"- In-season test vs persistence: {cmp_text(cfg, m)} (`reports/tables/phase3_comparisons.csv`).\n"
               "- On the post-season dry-down its MAE is far above persistence's in most sectors: it was trained on "
               "irrigated periods only.\n"), ""]
    return "\n".join(out)


def cmp_text(cfg: dict, m: dict) -> str:
    """One-line comparison with persistence from the Phase 3 comparison table."""
    c = pd.read_csv(cfg["paths"]["tables_dir"] / "phase3_comparisons.csv")
    r = c[(c["x"] == m["id"]) & (c["y"] == cfg["persistence_id"]) & (c["test_set"] == "test")].iloc[0]
    return (f"MAE difference {r.MAE_diff:+.3f} % VWC, 95 % CI [{r.ci95_lo:+.3f}, {r.ci95_hi:+.3f}], "
            f"{r.result}, lower MAE in {r.sectors_won_by_x} of {r.n_sectors} sectors")


def cfg_features(cfg: dict, m: dict) -> list[str]:
    from src.data.load import feature_sets
    return feature_sets(cfg)[m["fs"]]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase3.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    T = cfg["paths"]["tables_dir"]
    test = pd.read_csv(T / "phase3_metrics_by_sector.csv")
    val = pd.read_csv(T / "phase2_stageABC_sector_metrics.csv")
    ws = pd.read_csv(T / "phase3_water_status.csv")
    tl = pd.read_csv(cfg["paths"]["test_log_csv"])
    for m in cfg["phase3_models"]:
        p = cfg["paths"]["models_dir"] / f"{m['name']}-v1.0" / "model_card.md"
        p.write_text(card(cfg, m, test, val, ws, tl), encoding="utf-8")
        print("wrote", p)


if __name__ == "__main__":
    main()
