"""Phase 3 analysis (DECISIONS D-31 ... D-33): every metric, CI, test and figure from the saved prediction files.

Nothing here loads a model or re-predicts on test (R-32). Inputs:
    data/processed/phase3_test_predictions.csv     (the single Phase 3 run)
    data/processed/phase1_adamo_test_predictions.csv  (Adamo reproduction, Phase 1, reused: R-28)
    data/processed/phase3_permutation_importance.csv, phase3_sensitivity.csv, phase3_shap_<id>.csv
    reports/tables/phase2_water_check_long.csv     (validation-period water check, D-27 / D-32)
Stage ``learning`` is the exception that trains models: it uses the training and validation splits only
(D-33), never test rows.

``--rehearsal`` reads data/interim/phase3_rehearsal/ (validation predictions) and writes there.

Usage:
    python -m src.evaluation.phase3_analysis --config configs/phase3.yaml --stage analyse
    python -m src.evaluation.phase3_analysis --config configs/phase3.yaml --stage learning
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from src.data.audit import df_to_markdown
from src.evaluation.metrics import mape, regression_and_class_metrics
from src.features.trackm import agronomic_class
from src.utils import load_config

REPRO = "R0"
REPRO_NAME = "adamo-reproduction"


# --------------------------------------------------------------------------------------------- data
def outputs(cfg: dict, rehearsal: bool) -> dict[str, Path]:
    if rehearsal:
        base = cfg["paths"]["interim_dir"] / "phase3_rehearsal"
        d = {"data": base, "tables": base / "tables", "figures": base / "figures"}
    else:
        d = {"data": cfg["paths"]["processed_dir"], "tables": cfg["paths"]["tables_dir"],
             "figures": cfg["paths"]["figures_dir"]}
    for v in d.values():
        v.mkdir(parents=True, exist_ok=True)
    return d


def load_predictions(cfg: dict, out: dict, rehearsal: bool) -> pd.DataFrame:
    """All per-seed predictions, plus the Adamo reproduction (Phase 1 file) in the real run."""
    name = "rehearsal_predictions.csv" if rehearsal else "phase3_test_predictions.csv"
    p = pd.read_csv(out["data"] / name, parse_dates=["ts", "target_ts"])
    if not rehearsal:
        r = pd.read_csv(cfg["paths"]["processed_dir"] / cfg["adamo_repro_predictions"], parse_dates=["ts"])
        r = r.rename(columns={"split": "test_set", "y_pred_adamo": "y_pred"})
        r = r.assign(model_id=REPRO, model=REPRO_NAME, seed=cfg["seed"])
        key = p[p["model_id"] == cfg["persistence_id"]][["sector", "ts", "test_set", "y_t", "target_ts", "y_true"]]
        r = r.merge(key, on=["sector", "ts", "test_set"], how="inner", suffixes=("_r", ""))
        if len(r) != len(key) or not np.allclose(r["y_true_r"], r["y_true"]):
            raise ValueError("Phase 1 Adamo test rows do not match the Phase 3 test rows")
        p = pd.concat([p, r.drop(columns="y_true_r")], ignore_index=True)
    return p


def seed_mean(p: pd.DataFrame) -> pd.DataFrame:
    """One row per (model, sector, test set, ts): seed-mean prediction and seed-mean absolute error (D-30)."""
    p = p.assign(ae=(p["y_pred"] - p["y_true"]).abs())
    g = p.groupby(["model_id", "model", "sector", "test_set", "ts"], sort=True)
    return g.agg(y_true=("y_true", "first"), y_t=("y_t", "first"), y_pred=("y_pred", "mean"),
                 ae=("ae", "mean"), n_seeds=("seed", "nunique")).reset_index()


# --------------------------------------------------------------------------------------------- metrics
def metric_table(cfg: dict, p: pd.DataFrame) -> pd.DataFrame:
    """Per model x sector x test set: every metric, mean over seeds (MAE also ± seed std)."""
    rows = []
    for (mid, mname, s, ts_), d in p.groupby(["model_id", "model", "sector", "test_set"]):
        per = []
        for seed, ds in d.groupby("seed"):
            mt = regression_and_class_metrics(ds["y_true"].to_numpy(), ds["y_pred"].to_numpy(), cfg["thresholds"][s])
            mt["MAPE_pct"] = mape(ds["y_true"].to_numpy(), ds["y_pred"].to_numpy())
            per.append(mt)
        per = pd.DataFrame(per)
        rec = {"model_id": mid, "model": mname, "sector": s, "test_set": ts_, "n_seeds": len(per)}
        rec |= per.mean(numeric_only=True).to_dict()
        rec["MAE_seed_std"] = float(per["MAE"].std(ddof=1)) if len(per) > 1 else 0.0
        rows.append(rec)
    return pd.DataFrame(rows)


def overall_table(mt: pd.DataFrame, sm: pd.DataFrame) -> pd.DataFrame:
    """Unweighted mean over sectors (primary) and pooled-sample MAE per model and test set."""
    rows = []
    for (mid, mname, ts_), d in mt.groupby(["model_id", "model", "test_set"]):
        pooled = sm[(sm["model_id"] == mid) & (sm["test_set"] == ts_)]["ae"].mean()
        rows.append({"model_id": mid, "model": mname, "test_set": ts_, "n_sectors": len(d),
                     "MAE_unweighted_mean": d["MAE"].mean(), "MAE_pooled_samples": pooled,
                     "RMSE_mean": d["RMSE"].mean(), "R2_mean": d["R2"].mean(), "MAPE_mean": d["MAPE_pct"].mean(),
                     "F1_macro_mean": d["F1_macro"].mean(), "Accuracy_mean": d["Accuracy"].mean(),
                     "bias_mean": d["bias"].mean(), "max_abs_err": d["max_abs_err"].max(),
                     "n_rows": int(d["n"].sum())})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- comparisons
def block_indices(ts: np.ndarray, hours: float, B: int, rng: np.random.Generator) -> np.ndarray:
    """B x n row indices from moving time blocks (D-31 as amended): a block is every row with t in
    [t_i, t_i + hours) for a start row i drawn uniformly; blocks are appended until n rows, then truncated."""
    n = len(ts)
    t = ts.astype("datetime64[ns]").astype(np.int64)
    ends = np.searchsorted(t, t + int(hours * 3600e9), side="left")          # block of row i = [i, ends[i])
    out = np.empty((B, n), dtype=np.int64)
    for b in range(B):
        parts, total = [], 0
        while total < n:
            i = int(rng.integers(0, n))
            parts.append(np.arange(i, ends[i]))
            total += ends[i] - i
        out[b] = np.concatenate(parts)[:n]
    return out


def compare(sm: pd.DataFrame, x: str, y: str, test_set: str, hours: float, B: int, seed: int) -> dict:
    """MAE difference x − y (unweighted mean over sectors), block-bootstrap CI, Wilcoxon, sectors won."""
    rng = np.random.default_rng(seed)
    a = sm[(sm["model_id"] == x) & (sm["test_set"] == test_set)]
    b = sm[(sm["model_id"] == y) & (sm["test_set"] == test_set)]
    m = a.merge(b, on=["sector", "ts"], suffixes=("_x", "_y")).sort_values(["sector", "ts"])
    sectors = sorted(m["sector"].unique())
    boot = np.zeros(B)
    boot_sum = np.zeros(B)                      # D-36: pooled-row sensitivity, same block draws
    mae_x, mae_y = [], []
    for s in sectors:
        d = m[m["sector"] == s]
        dx, dy = d["ae_x"].to_numpy(), d["ae_y"].to_numpy()
        mae_x.append(dx.mean())
        mae_y.append(dy.mean())
        idx = block_indices(d["ts"].to_numpy(), hours, B, rng)
        boot += (dx[idx] - dy[idx]).mean(axis=1)
        boot_sum += (dx[idx] - dy[idx]).sum(axis=1)
    boot /= len(sectors)
    boot_pooled = boot_sum / len(m)
    pdiff = float(m["ae_x"].mean() - m["ae_y"].mean())
    plo, phi = np.percentile(boot_pooled, [2.5, 97.5])
    diff = float(np.mean(mae_x) - np.mean(mae_y))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    mx, my = np.array(mae_x), np.array(mae_y)
    try:
        w = wilcoxon(mx, my, alternative="two-sided", method="exact")
        wp, ws = float(w.pvalue), float(w.statistic)
    except ValueError:
        wp, ws = np.nan, np.nan
    won = int((mx < my).sum())
    verdict = ("better" if hi < 0 else "worse" if lo > 0 else "not distinguishable")
    return {"x": x, "y": y, "test_set": test_set, "n_sectors": len(sectors), "n_rows": len(m),
            "MAE_x_mean": float(np.mean(mae_x)), "MAE_y_mean": float(np.mean(mae_y)), "MAE_diff": diff,
            "ci95_lo": float(lo), "ci95_hi": float(hi), "wilcoxon_W": ws, "wilcoxon_p": wp,
            "sectors_won_by_x": won, "per_sector_diff": " / ".join(f"S{s} {u - v:+.3f}" for s, u, v in zip(sectors, mae_x, mae_y)),
            "result": verdict,
            "pooled_rows_MAE_diff": pdiff, "pooled_rows_ci95_lo": float(plo), "pooled_rows_ci95_hi": float(phi),
            "pooled_rows_result": "better" if phi < 0 else "worse" if plo > 0 else "not distinguishable"}


def comparisons(cfg: dict, sm: pd.DataFrame) -> pd.DataFrame:
    bs = cfg["bootstrap"]
    W_, A_, P_ = cfg["winner_id"], cfg["best_adamo_id"], cfg["persistence_id"]
    ids = sorted(sm["model_id"].unique())
    pairs = [(W_, A_, "R-29 (a): winner vs best Adamo"), (W_, P_, "R-29 (b): winner vs persistence")]
    if REPRO in ids:
        pairs.append((W_, REPRO, "reference: winner vs Adamo reproduction (Phase 1 test run, trained on train + validation, A-22)"))
    pairs += [(m, P_, "model vs persistence") for m in ids if m not in (P_, W_)]
    pairs.append((A_, REPRO, "best Adamo vs reproduction") if REPRO in ids else (A_, P_, "best Adamo vs persistence"))
    rows = []
    for ts_ in sorted(sm["test_set"].unique()):
        for x, y, what in dict.fromkeys(pairs):
            if x in ids and y in ids:
                rows.append({"comparison": what} | compare(sm, x, y, ts_, bs["block_hours"], bs["n_boot"], cfg["seed"]))
    return pd.DataFrame(rows)


def verdict_sentences(cfg: dict, cmp: pd.DataFrame, names: dict[str, str], main_set: str) -> list[str]:
    """R-29: two sentences, each with CI, Wilcoxon and sectors won."""
    out = []
    for (x, y), lab in (((cfg["winner_id"], cfg["best_adamo_id"]), "(a)"), ((cfg["winner_id"], cfg["persistence_id"]), "(b)")):
        r = cmp[(cmp["x"] == x) & (cmp["y"] == y) & (cmp["test_set"] == main_set)].iloc[0]
        stat = (f"MAE difference {r.MAE_diff:+.3f} % VWC (unweighted mean over sectors; block-bootstrap 95 % CI "
                f"[{r.ci95_lo:+.3f}, {r.ci95_hi:+.3f}]), Wilcoxon signed-rank on the {r.n_sectors} per-sector MAEs "
                f"p = {r.wilcoxon_p:.3f}, lower MAE in {r.sectors_won_by_x} of {r.n_sectors} sectors")
        if r.result == "better":
            head = f"{lab} The winner ({names[x]}) is better than {names[y]} on the in-season test set"
        elif r.result == "worse":
            head = f"{lab} The winner ({names[x]}) is worse than {names[y]} on the in-season test set"
        else:
            head = f"{lab} The winner ({names[x]}) is not distinguishable from {names[y]} on the in-season test set"
        out.append(f"{head}: {stat}.")
    return out


# --------------------------------------------------------------------------------------------- water status
def water_status(cfg: dict) -> pd.DataFrame:
    """D-32: the D-27 status per (model, sector, input) with 'borderline' cases marked."""
    long = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_water_check_long.csv")
    rows = []
    models = cfg["phase3_models"] + [{"id": REPRO, "name": REPRO_NAME, "algo": "adamo_repro", "target": "level", "fs": "F0"}]
    for m in models:
        d = long[(long["model"] == m["algo"]) & (long["target_type"] == m["target"]) & (long["feature_set"] == m["fs"])
                 & (long["variant"] == "A_per_sector")]
        for r in d.itertuples():
            st = r.status
            if st in ("pass", "fail"):
                near = abs(r.pdp_rise_median_episode - r.threshold_vwc) <= cfg["borderline_rel"] * r.threshold_vwc
                flat = abs(r.pdp_slope_per_L) <= cfg["borderline_slope_abs"] and r.pdp_rise_median_episode > 0
                if near or flat:
                    st = f"borderline ({r.status})"
            rows.append({"model_id": m["id"], "model": m["name"], "sector": r.sector, "input": r.input,
                         "pdp_slope_per_L": r.pdp_slope_per_L, "pdp_rise_median_episode": r.pdp_rise_median_episode,
                         "threshold_vwc": r.threshold_vwc, "measured_ci95": r.measured_ci95, "status": st})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------- figures
def gapped(x: pd.Series, y: pd.Series, max_gap_hours: float = 3.0) -> tuple[np.ndarray, np.ndarray]:
    """Insert NaN where consecutive times are more than max_gap_hours apart, so lines do not bridge gaps."""
    x = pd.Series(x).reset_index(drop=True)
    y = pd.Series(y).reset_index(drop=True).astype(float)
    brk = np.where(x.diff() > pd.Timedelta(hours=max_gap_hours))[0]
    xs = list(x)
    ys = list(y)
    for k in brk[::-1]:
        xs.insert(k, x[k - 1] + (x[k] - x[k - 1]) / 2)
        ys.insert(k, np.nan)
    return np.array(xs), np.array(ys, dtype=float)


def model_colors(cfg: dict) -> dict[str, str]:
    from src.viz import style
    c = style.CATEGORICAL
    return {"M1": c[0], "M4": c[1], "M3": c[2], "M2": c[3], "M6": c[4], REPRO: c[6], "M5": style.INK_2}


def figures(cfg: dict, out: dict, p: pd.DataFrame, sm: pd.DataFrame, mt: pd.DataFrame, cmp: pd.DataFrame,
            names: dict[str, str], main_set: str) -> list[str]:
    from src.viz import style
    import matplotlib.pyplot as plt
    style.apply_style()
    col = model_colors(cfg)
    S = cfg["sectors"]
    F = out["figures"]
    dpi = cfg["figure_dpi"]
    made = []
    W_, A_, P_ = cfg["winner_id"], cfg["best_adamo_id"], cfg["persistence_id"]
    order = [m for m in ["M1", "M2", "M3", "M4", "M6", REPRO, "M5"] if m in set(sm["model_id"])]
    main = sm[sm["test_set"] == main_set]

    # 1. predicted vs actual, one panel per sector: winner and best Adamo
    fig, axes = plt.subplots(1, len(S), figsize=(16, 3.6))
    for ax, s in zip(axes, S):
        for mid in (A_, W_):
            d = main[(main["model_id"] == mid) & (main["sector"] == s)]
            ax.scatter(d["y_true"], d["y_pred"], s=6, alpha=0.45, color=col[mid], label=names[mid], lw=0)
        d = main[main["sector"] == s]
        lo, hi = float(min(d["y_true"].min(), d["y_pred"].min())), float(max(d["y_true"].max(), d["y_pred"].max()))
        ax.plot([lo, hi], [lo, hi], color=style.INK, lw=0.8, ls="--")
        ax.set_title(f"Sector {s}", loc="left", fontsize=9)
        ax.set_xlabel("Actual moisture at t + 24 h (% VWC)")
    axes[0].set_ylabel("Predicted moisture (% VWC)")
    axes[0].legend(fontsize=7, loc="upper left", markerscale=2)
    fig.suptitle(f"Predicted vs actual, {main_set} set (dashed: y = x)", x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, F / "phase3_pred_vs_actual", dpi=dpi, pdf=True)
    made.append("phase3_pred_vs_actual")

    # 2. time-series overlay per sector: actual, winner, best Adamo, persistence
    fig, axes = plt.subplots(len(S), 1, figsize=(12, 2.3 * len(S)))
    for ax, s in zip(axes, S):
        d0 = main[(main["model_id"] == W_) & (main["sector"] == s)].sort_values("ts")
        tt = d0["ts"] + pd.Timedelta(hours=cfg["horizon_hours"])
        ax.plot(*gapped(tt, d0["y_true"]), color=style.INK, lw=1.4, label="actual")
        for mid, ls in ((W_, "-"), (A_, "-"), (P_, ":")):
            d = main[(main["model_id"] == mid) & (main["sector"] == s)].sort_values("ts")
            ax.plot(*gapped(d["ts"] + pd.Timedelta(hours=cfg["horizon_hours"]), d["y_pred"]), color=col[mid], lw=1.0,
                    ls=ls, label=names[mid])
        ax.set_title(f"Sector {s}", loc="left", fontsize=9)
        ax.set_ylabel("Moisture (% VWC)")
    axes[-1].set_xlabel("Target time (t + 24 h); lines are broken where readings are more than 3 h apart")
    axes[0].legend(fontsize=7, ncol=4, loc="lower left", bbox_to_anchor=(0, 1.15))
    fig.tight_layout()
    style.save(fig, F / "phase3_timeseries", dpi=dpi, pdf=True)
    made.append("phase3_timeseries")

    # 3. residual histogram and 4. residuals vs predicted (winner and best Adamo)
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for mid in (A_, W_):
        d = main[main["model_id"] == mid]
        r = d["y_pred"] - d["y_true"]
        axes[0].hist(r, bins=60, color=col[mid], alpha=0.55, label=names[mid])
        axes[1].scatter(d["y_pred"], r, s=5, alpha=0.4, color=col[mid], lw=0, label=names[mid])
    axes[0].set_xlabel("Residual = predicted − actual (% VWC)")
    axes[0].set_ylabel("Rows")
    axes[1].axhline(0, color=style.INK, lw=0.8)
    axes[1].set_xlabel("Predicted moisture (% VWC)")
    axes[1].set_ylabel("Residual (% VWC)")
    axes[0].legend(fontsize=7)
    axes[0].set_title("Residual distribution", loc="left", fontsize=10)
    axes[1].set_title("Residuals vs predicted", loc="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, F / "phase3_residuals", dpi=dpi, pdf=True)
    made.append("phase3_residuals")

    # 5. MAE per sector (grouped bars, seed std as error bar)
    m_ = mt[mt["test_set"] == main_set]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    wbar = 0.8 / len(order)
    for i, mid in enumerate(order):
        d = m_[m_["model_id"] == mid].set_index("sector").reindex(S)
        ax.bar(np.arange(len(S)) + (i - (len(order) - 1) / 2) * wbar, d["MAE"], width=wbar * 0.92,
               yerr=d["MAE_seed_std"], color=col[mid], label=names[mid], error_kw={"elinewidth": 0.7, "capsize": 1.5})
    ax.set_xticks(np.arange(len(S)))
    ax.set_xticklabels([f"Sector {s}" for s in S])
    ax.set_ylabel("MAE (% VWC)")
    ax.set_axisbelow(True)
    ax.legend(fontsize=7, ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0))
    ax.set_title(f"MAE per sector, {main_set} set (error bar: std over 5 seeds, stochastic models)", loc="left",
                 fontsize=10, pad=34)
    fig.tight_layout()
    style.save(fig, F / "phase3_mae_per_sector", dpi=dpi, pdf=True)
    made.append("phase3_mae_per_sector")

    # 6. final comparison: MAE difference vs persistence with block-bootstrap CI
    c = cmp[(cmp["test_set"] == main_set) & (cmp["y"] == P_)].copy()
    c = c.drop_duplicates("x").set_index("x").reindex([m for m in order if m != P_]).dropna(subset=["MAE_diff"])
    fig, ax = plt.subplots(figsize=(8.5, 0.5 * len(c) + 1.5))
    yy = np.arange(len(c))[::-1]
    ax.set_axisbelow(True)
    ax.barh(yy, c["MAE_diff"], height=0.6, color=[col[i] for i in c.index],
            xerr=[c["MAE_diff"] - c["ci95_lo"], c["ci95_hi"] - c["MAE_diff"]],
            error_kw={"ecolor": style.INK, "elinewidth": 1, "capsize": 3})
    for yi, v in zip(yy, c["MAE_diff"]):
        ax.text(v, yi + 0.36, f"{v:+.2f}", ha="center", va="bottom", fontsize=7, color=style.INK)
    ax.axvline(0, color=style.INK, lw=0.8)
    ax.set_yticks(yy)
    ax.set_yticklabels([names[i] for i in c.index], fontsize=8)
    ax.set_xlabel("MAE − MAE persistence (% VWC), unweighted mean over sectors\n"
                  "negative = better than persistence; error bar = moving-block bootstrap 95 % CI")
    ax.set_title(f"Final comparison against persistence, {main_set} set", loc="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, F / "phase3_comparison_ci", dpi=dpi, pdf=True)
    made.append("phase3_comparison_ci")

    # 7. confusion matrices (agronomic classes, seed-mean prediction): winner, best Adamo, persistence
    cls = cfg["class_names"]
    show = [x for x in (W_, A_, REPRO, P_) if x in set(main["model_id"])]
    fig, axes = plt.subplots(1, len(show), figsize=(3.7 * len(show), 3.6))
    for ax, mid in zip(np.atleast_1d(axes), show):
        d = main[main["model_id"] == mid]
        ct = np.concatenate([agronomic_class(g["y_true"].to_numpy(), cfg["thresholds"][s]) for s, g in d.groupby("sector")])
        cp = np.concatenate([agronomic_class(g["y_pred"].to_numpy(), cfg["thresholds"][s]) for s, g in d.groupby("sector")])
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(ct, cp, labels=list(range(len(cls))))   # codes 0-4
        ax.imshow(cm, cmap="Blues")
        for i in range(len(cls)):
            for j in range(len(cls)):
                ax.text(j, i, int(cm[i, j]), ha="center", va="center", fontsize=7,
                        color="white" if cm[i, j] > cm.max() / 2 else style.INK)
        ax.set_xticks(range(len(cls)))
        ax.set_xticklabels(cls, rotation=45, ha="right", fontsize=7)
        ax.set_yticks(range(len(cls)))
        ax.set_yticklabels(cls, fontsize=7)
        ax.set_xlabel("Predicted class")
        ax.set_title(names[mid], loc="left", fontsize=8)
        ax.grid(False)
    np.atleast_1d(axes)[0].set_ylabel("Actual class")
    fig.suptitle(f"Agronomic-class confusion matrices (Table 2 thresholds), {main_set} set, all sectors (rows)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, F / "phase3_confusion", dpi=dpi, pdf=True)
    made.append("phase3_confusion")

    # 8. paper Fig. 5 equivalent: class distribution of actual vs predicted targets per sector
    fig, axes = plt.subplots(1, len(S), figsize=(16, 3.4), sharey=True)
    for ax, s in zip(axes, S):
        bars = {"actual": main[(main["model_id"] == W_) & (main["sector"] == s)]["y_true"]}
        for mid in (W_, A_):
            bars[names[mid].split(" (")[0]] = main[(main["model_id"] == mid) & (main["sector"] == s)]["y_pred"]
        bottom = np.zeros(len(bars))
        for code, k in enumerate(cls):
            share = np.array([np.mean(agronomic_class(v.to_numpy(), cfg["thresholds"][s]) == code) * 100
                              for v in bars.values()])
            ax.bar(range(len(bars)), share, bottom=bottom, color=style.CLASS_COLORS[k], label=k, width=0.7,
                   edgecolor="white", linewidth=1)
            bottom += share
        ax.set_xticks(range(len(bars)))
        ax.set_xticklabels(list(bars), rotation=20, ha="right", fontsize=7)
        ax.set_title(f"Sector {s}", loc="left", fontsize=9)
    axes[0].set_ylabel("Share of rows (%)")
    axes[-1].legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.suptitle(f"Agronomic-class distribution of the 24-h target, actual vs predicted ({main_set} set; cf. paper Fig. 5)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, F / "phase3_class_distribution", dpi=dpi, pdf=True)
    made.append("phase3_class_distribution")
    return made


def extra_figures(cfg: dict, out: dict, names: dict[str, str]) -> list[str]:
    """Permutation importance, SHAP (paper Fig. 7) and sensitivity (paper Fig. 6) from the saved run files."""
    from src.viz import style
    import matplotlib.pyplot as plt
    style.apply_style()
    col = model_colors(cfg)
    F, D, dpi = out["figures"], out["data"], cfg["figure_dpi"]
    made = []
    pi = pd.read_csv(D / "phase3_permutation_importance.csv")
    ids = [m for m in ["M1", "M2", "M3", "M4", "M6"] if m in set(pi["model_id"])]
    fig, axes = plt.subplots(1, len(ids), figsize=(4.2 * len(ids), 5))
    for ax, mid in zip(axes, ids):
        d = pi[pi["model_id"] == mid].groupby("feature")["mae_increase_mean"].mean().sort_values().tail(12)
        ax.barh(range(len(d)), d.to_numpy(), color=col[mid], height=0.7)
        ax.set_yticks(range(len(d)))
        ax.set_yticklabels(d.index, fontsize=7)
        ax.axvline(0, color=style.INK, lw=0.6)
        ax.set_xlabel("MAE increase when shuffled (% VWC)\nmean over sectors, 10 repeats")
        ax.set_title(names[mid], loc="left", fontsize=8)
        ax.set_axisbelow(True)
    fig.suptitle("Permutation importance on the in-season test rows (top 12 inputs; computed in the single run)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, F / "phase3_permutation_importance", dpi=dpi, pdf=True)
    made.append("phase3_permutation_importance")

    shp = {mid: pd.read_csv(D / f"phase3_shap_{mid}.csv") for mid in ("M3", "M4") if (D / f"phase3_shap_{mid}.csv").exists()}
    if shp:
        fig, axes = plt.subplots(1, 2 * len(shp), figsize=(8 * len(shp), 5.5),
                                 gridspec_kw={"width_ratios": [1, 1.3] * len(shp)})
        for k, (mid, d) in enumerate(shp.items()):
            sc = [c for c in d.columns if c.startswith("shap__")]
            feats = [c[6:] for c in sc]
            imp = d[sc].abs().mean().to_numpy()
            o = np.argsort(imp)
            a1, a2 = axes[2 * k], axes[2 * k + 1]
            a1.barh(range(len(o)), imp[o], color=col[mid], height=0.7)
            a1.set_yticks(range(len(o)))
            a1.set_yticklabels([feats[i] for i in o], fontsize=7)
            a1.set_xlabel("Mean |SHAP| (% VWC)")
            a1.set_title(f"{names[mid]}\nmean |SHAP| (cf. paper Fig. 7)", loc="left", fontsize=8)
            top = o[-10:]
            for j, i in enumerate(top):
                x = d[f"x__{feats[i]}"].to_numpy(float)
                v = d[sc[i]].to_numpy(float)
                ok = np.isfinite(x)
                rank = np.full(len(x), 0.5)
                if ok.sum() > 1:
                    rank[ok] = pd.Series(x[ok]).rank(pct=True).to_numpy()
                jit = np.random.default_rng(0).uniform(-0.25, 0.25, len(v))
                a2.scatter(v, j + jit, c=rank, cmap="coolwarm", s=3, alpha=0.6, lw=0, vmin=0, vmax=1)
            a2.set_yticks(range(len(top)))
            a2.set_yticklabels([feats[i] for i in top], fontsize=7)
            a2.axvline(0, color=style.INK, lw=0.6)
            a2.set_xlabel("SHAP value (% VWC; colour: input value low → high)")
            a2.set_title("SHAP summary, top 10", loc="left", fontsize=8)
        fig.suptitle("SHAP of the tree models on the in-season test rows (output: Δ for LightGBM-Δ, level for the "
                     "Adamo-type XGBoost)", x=0.01, ha="left", fontsize=10)
        fig.tight_layout()
        style.save(fig, F / "phase3_shap", dpi=dpi, pdf=True)
        made.append("phase3_shap")

    se = pd.read_csv(D / "phase3_sensitivity.csv")
    ids = [m for m in ["M1", "M2", "M3", "M4", "M6"] if m in set(se["model_id"])]
    S = cfg["sectors"]
    fig, axes = plt.subplots(len(ids), len(S), figsize=(16, 2.4 * len(ids)), sharex=True)
    for i, mid in enumerate(ids):
        for j, s in enumerate(S):
            ax = axes[i, j]
            d = se[(se["model_id"] == mid) & (se["sector"] == s)]
            pls = list(dict.fromkeys(d["placement"]))
            mins = cfg["sensitivity_minutes"]
            for k, pl in enumerate(pls):
                data = [d[(d["minutes"] == m) & (d["placement"] == pl)]["delta_pred"].to_numpy() for m in mins]
                pos = np.arange(len(mins)) + (k - (len(pls) - 1) / 2) * 0.35
                bp = ax.boxplot(data, positions=pos, widths=0.3, showfliers=False, patch_artist=True)
                for b in bp["boxes"]:
                    b.set_facecolor(col[mid] if k == 0 else "white")
                    b.set_edgecolor(col[mid])
                for part in ("medians", "whiskers", "caps"):
                    for ln in bp[part]:
                        ln.set_color(style.INK_2)
            ax.axhline(0, color=style.AXIS, lw=0.6)
            ax.set_xticks(range(len(mins)))
            ax.set_xticklabels([str(m) for m in mins], fontsize=7)
            if i == 0:
                ax.set_title(f"Sector {s}", loc="left", fontsize=9)
            if j == 0:
                lab = names[mid] + ("\nfilled: first hour, open: last hour" if len(pls) > 1 else "")
                ax.set_ylabel(f"{lab}\nΔ predicted (% VWC)", fontsize=7)
            if i == len(ids) - 1:
                ax.set_xlabel("Added irrigation (min)")
    fig.suptitle("Sensitivity of the predicted 24-h moisture to an added irrigation pulse, in-season test rows "
                 "(cf. paper Fig. 6)", x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, F / "phase3_sensitivity", dpi=dpi, pdf=True)
    made.append("phase3_sensitivity")
    return made


# --------------------------------------------------------------------------------------------- tables
def paper_table(cfg: dict, mt: pd.DataFrame, main_set: str, names: dict[str, str]) -> pd.DataFrame:
    """CLAUDE.md condition (3): Table 3 (p. 11) next to our test values; indicative (protocols differ)."""
    rows = []
    for s in cfg["sectors"]:
        t3 = cfg["paper_table3"][s]
        for met in ("MAE", "R2", "F1_macro", "Accuracy"):
            rec = {"sector": s, "metric": met, "paper_Table3_p11": t3[met]}
            for mid in (REPRO, cfg["best_adamo_id"], cfg["winner_id"]):
                d = mt[(mt["model_id"] == mid) & (mt["sector"] == s) & (mt["test_set"] == main_set)]
                if len(d):
                    rec[names[mid]] = round(float(d[met].iloc[0]), 3)
            rows.append(rec)
    return pd.DataFrame(rows)


def error_analysis(cfg: dict, sm: pd.DataFrame) -> pd.DataFrame:
    """Where the error comes from (no model is called): planned water 0 vs > 0, actual class, last 3 days of the
    window, and the share of the total absolute error carried by the worst 5 % of rows."""
    from src.data.split import load_trackm
    w = pd.concat([load_trackm(cfg, s)[["ts", "water_vol_to_24h"]].assign(sector=s) for s in cfg["sectors"]])
    d = sm.merge(w, on=["sector", "ts"], how="left")
    rows = []
    for (mid, mname, s, ts_), g in d.groupby(["model_id", "model", "sector", "test_set"]):
        cls = agronomic_class(g["y_true"].to_numpy(), cfg["thresholds"][s])
        last3 = g["ts"] >= g["ts"].max() - pd.Timedelta(days=3)
        ae = np.sort(g["ae"].to_numpy())[::-1]
        k = max(1, int(np.ceil(0.05 * len(ae))))
        rec = {"model_id": mid, "model": mname, "sector": s, "test_set": ts_, "n": len(g), "MAE": g["ae"].mean(),
               "MAE_no_water_planned": g.loc[g["water_vol_to_24h"] == 0, "ae"].mean(),
               "n_no_water_planned": int((g["water_vol_to_24h"] == 0).sum()),
               "MAE_water_planned": g.loc[g["water_vol_to_24h"] > 0, "ae"].mean(),
               "MAE_last_3_days": g.loc[last3, "ae"].mean(), "n_last_3_days": int(last3.sum()),
               "MAE_before_last_3_days": g.loc[~last3, "ae"].mean(),
               "share_abs_error_worst_5pct_rows": float(ae[:k].sum() / ae.sum()) if ae.sum() > 0 else np.nan,
               "bias": float((g["y_pred"] - g["y_true"]).mean())}
        for code, name in enumerate(cfg["class_names"]):
            m = cls == code
            rec[f"MAE_actual_{name}"] = g.loc[m, "ae"].mean() if m.any() else np.nan
        rows.append(rec)
    return pd.DataFrame(rows)


def block_counts(cfg: dict, sm: pd.DataFrame) -> pd.DataFrame:
    """D-35: per sector and test set, independent 24-h windows and the blocks drawn per bootstrap resample."""
    hours, B = cfg["bootstrap"]["block_hours"], cfg["bootstrap"]["n_boot"]
    one = sm[sm["model_id"] == cfg["persistence_id"]]
    rows = []
    for (s, ts_), g in one.groupby(["sector", "test_set"]):
        t = np.sort(g["ts"].to_numpy().astype("datetime64[ns]"))
        n = len(t)
        win = np.unique(((t - t[0]) // np.timedelta64(int(hours * 3600), "s")).astype(np.int64))
        ti = t.astype(np.int64)
        ends = np.searchsorted(ti, ti + int(hours * 3600e9), side="left")
        rng = np.random.default_rng(cfg["seed"])
        counts = np.empty(B, dtype=np.int64)
        for b in range(B):
            k, total = 0, 0
            while total < n:
                i = int(rng.integers(0, n))
                total += ends[i] - i
                k += 1
            counts[b] = k
        rows.append({"sector": s, "test_set": ts_, "n_rows": n,
                     "span_days": float((t[-1] - t[0]) / np.timedelta64(1, "D")),
                     "independent_24h_windows": len(win), "blocks_per_resample_mean": float(counts.mean()),
                     "blocks_per_resample_min": int(counts.min()), "blocks_per_resample_max": int(counts.max()),
                     "rows_per_block_mean": float(np.mean(ends - np.arange(n)))})
    return pd.DataFrame(rows)


def kpi_table(cfg: dict, mt: pd.DataFrame, p: pd.DataFrame) -> pd.DataFrame:
    """D-38: proposal KPI RMSE < threshold (% VWC): unweighted mean of sector RMSEs (decides met), pooled-row RMSE (per seed, then mean over seeds, as for the sector metrics)."""
    k = cfg["kpi"]
    rows = []
    for (mid, mname, ts_), g in mt.groupby(["model_id", "model", "test_set"]):
        r = p[(p["model_id"] == mid) & (p["test_set"] == ts_)]
        pooled = float(r.groupby("seed").apply(lambda q: np.sqrt(np.mean((q["y_pred"] - q["y_true"]) ** 2))).mean())
        mean_rmse = float(g["RMSE"].mean())
        rows.append({"kpi": k["name"], "data_type": k["data_type"], "model_id": mid, "model": mname, "test_set": ts_,
                     "RMSE_unweighted_sector_mean": mean_rmse, "RMSE_pooled_rows": pooled,
                     "sectors_below_threshold": ", ".join(f"S{s}" for s in g.loc[g["RMSE"] < k["rmse_max"], "sector"]) or "none",
                     "threshold": k["rmse_max"], "met": "met" if mean_rmse < k["rmse_max"] else "not met"})
    return pd.DataFrame(rows)


def level_by_split(cfg: dict) -> pd.DataFrame:
    """Mean and median current moisture per sector and split (data only, no model): shows level shifts between the
    training period and the test period that explain mean-reversion bias."""
    from src.data.split import load_trackm
    a = pd.read_csv(cfg["paths"]["splits_dir"] / "trackM_split_assignments.csv", parse_dates=["ts"])
    rows = []
    for s in cfg["sectors"]:
        m = a[a["sector"] == s].merge(load_trackm(cfg, s)[["ts", "soil_moisture"]], on="ts")
        for sp, g in m.groupby("split"):
            rows.append({"sector": s, "split": sp, "n": len(g), "moisture_mean": g["soil_moisture"].mean(),
                         "moisture_median": g["soil_moisture"].median()})
    return pd.DataFrame(rows)


def analyse(cfg: dict, rehearsal: bool) -> None:
    out = outputs(cfg, rehearsal)
    T = out["tables"]
    p = load_predictions(cfg, out, rehearsal)
    names = {m["id"]: f"{m['name']} ({m['id']})" for m in cfg["phase3_models"]} | {REPRO: "Adamo reproduction (R0)"}
    main_set = "val" if rehearsal else "test"
    sm = seed_mean(p)
    mt = metric_table(cfg, p)
    ov = overall_table(mt, sm)
    cmp = comparisons(cfg, sm)
    ws = water_status(cfg)
    mt.to_csv(T / "phase3_metrics_by_sector.csv", index=False)
    ov.to_csv(T / "phase3_metrics_overall.csv", index=False)
    cmp.to_csv(T / "phase3_comparisons.csv", index=False)
    ws.to_csv(T / "phase3_water_status.csv", index=False)
    if not rehearsal:
        error_analysis(cfg, sm).to_csv(T / "phase3_error_analysis.csv", index=False)
        level_by_split(cfg).to_csv(T / "phase3_level_by_split.csv", index=False)
        block_counts(cfg, sm).to_csv(T / "phase3_bootstrap_blocks.csv", index=False)
        kpi_table(cfg, mt, p).to_csv(T / "phase3_kpi.csv", index=False)
    pt = paper_table(cfg, mt, main_set, names)
    pt.to_csv(T / "phase3_vs_paper.csv", index=False)
    sentences = verdict_sentences(cfg, cmp, names, main_set)
    roles = pd.DataFrame([{"id": m["id"], "model": m["name"], "role (frozen, R-30/R-31)": m["role"]}
                          for m in cfg["phase3_models"]])

    def fmtdf(d: pd.DataFrame) -> pd.DataFrame:
        d = d.copy()
        for c in d.columns:
            if d[c].dtype.kind == "f":
                d[c] = d[c].round(3)
        return d

    wide = mt.pivot_table(index=["test_set", "model_id", "model"], columns="sector", values="MAE").round(3)
    wide.columns = [f"MAE S{c}" for c in wide.columns]
    md = ["# Phase 3 results (one test run, phase_tag `phase3`; DECISIONS D-30 … D-33)\n",
          f"Source: `{'rehearsal' if rehearsal else 'data/processed/phase3_test_predictions.csv'}` "
          "(+ the Phase 1 Adamo test predictions for R0). Every number below is computed from these files; "
          "nothing was re-predicted. MAE in % VWC.\n",
          "## Frozen models\n", df_to_markdown(roles),
          "\n## R-29 verdict (in-season test set)\n", *[f"- {x}" for x in sentences],
          "\n## Overall (primary: unweighted mean of the sector MAEs)\n", df_to_markdown(fmtdf(ov)),
          "\n## MAE per sector\n", df_to_markdown(wide.reset_index()),
          "\n## All metrics per sector (mean over seeds)\n", df_to_markdown(fmtdf(mt)),
          "\n## Comparisons (difference x − y; moving-block bootstrap 95 % CI; Wilcoxon on per-sector MAEs, "
          "min attainable two-sided p with 5 sectors = 0.0625)\n", df_to_markdown(fmtdf(cmp)),
          "\n## Comparison with the paper's Table 3 (p. 11) — indicative only (different target, split, cleaning)\n",
          df_to_markdown(pt),
          "\n## Water-check status (validation-period check, D-27; borderline per D-32)\n",
          df_to_markdown(fmtdf(ws)), ""]
    (T / "phase3_results.md").write_text("\n".join(md), encoding="utf-8")
    made = figures(cfg, out, p, sm, mt, cmp, names, main_set) + extra_figures(cfg, out, names)
    print("\n".join(sentences))
    print(ov.round(3).to_string())
    print(wide.to_string())
    print(cmp[["comparison", "x", "y", "test_set", "MAE_diff", "ci95_lo", "ci95_hi", "wilcoxon_p", "sectors_won_by_x",
               "result"]].round(3).to_string())
    print("figures:", made)


# --------------------------------------------------------------------------------------------- learning curve
def learning_curve(cfg: dict) -> None:
    """D-33: error vs training-set size on the VALIDATION split (first f of the training rows; never test)."""
    from src.data.load import feature_sets
    from src.models.phase2 import assignments, hybrid_terms, sector_data
    from src.models.phase3 import frozen_params
    from src.models.zoo import Candidate
    from src.viz import style
    import matplotlib.pyplot as plt
    asg = assignments(cfg)
    rows = []
    for m in cfg["phase3_models"]:
        feats = feature_sets(cfg)[m["fs"]]
        for s in cfg["sectors"]:
            data = sector_data(cfg, s, feats, asg)                      # train / gap / val only
            tr = data["tr"][np.argsort(data["df"]["ts"].iloc[data["tr"]].to_numpy())]
            params, hyb = frozen_params(cfg, m, s), hybrid_terms(cfg, m["algo"], s)
            for f in cfg["learning_curve_fractions"]:
                sub = tr[: max(2, int(round(f * len(tr))))]
                c = Candidate(m["algo"], m["target"], params, feats, seed=cfg["seed"], adamo_params=cfg["adamo_xgb"],
                              **({"a": hyb["a"]} if "a" in hyb else {}), **{k: v for k, v in hyb.items() if k != "a"})
                try:
                    c.fit(data["Xraw"].iloc[sub], data["Xff"].iloc[sub], data["y"][sub])
                    pr = c.predict(data["Xraw"].iloc[data["va"]], data["Xff"].iloc[data["va"]])
                    mae = float(np.mean(np.abs(pr - data["y"][data["va"]])))
                except ValueError:
                    mae = np.nan
                rows.append({"model_id": m["id"], "model": m["name"], "sector": s, "fraction": f,
                             "train_rows": len(sub), "val_MAE": mae})
    t = pd.DataFrame(rows)
    t.to_csv(cfg["paths"]["tables_dir"] / "phase3_learning_curve.csv", index=False)
    style.apply_style()
    col = model_colors(cfg)
    fig, ax = plt.subplots(figsize=(8, 4))
    g = t.groupby(["model_id", "model", "fraction"])["val_MAE"].mean().reset_index()
    for mid, d in g.groupby("model_id"):
        ax.plot(d["fraction"] * 100, d["val_MAE"], marker="o", color=col[mid], label=d["model"].iloc[0],
                ls=":" if mid == cfg["persistence_id"] else "-")
    ax.set_xlabel("Share of the training split used, earliest rows first (%)")
    ax.set_ylabel("Validation MAE (% VWC)\nunweighted mean over sectors")
    ax.legend(fontsize=7, ncol=2)
    ax.set_title("Learning curve on the validation split (frozen hyperparameters, seed 42; no test rows)",
                 loc="left", fontsize=10)
    fig.tight_layout()
    style.save(fig, cfg["paths"]["figures_dir"] / "phase3_learning_curve", dpi=cfg["figure_dpi"], pdf=True)
    print(t.pivot_table(index=["model_id", "fraction"], values="val_MAE").round(3).unstack(0).to_string())


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase3.yaml")
    ap.add_argument("--stage", choices=["analyse", "learning"], default="analyse")
    ap.add_argument("--rehearsal", action="store_true")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    if args.stage == "learning":
        learning_curve(cfg)
    else:
        analyse(cfg, args.rehearsal)


if __name__ == "__main__":
    main()
