"""Phase 1 reproduction ladder (R-11): Adamo vs persistence at L0-L3, then one test evaluation.

    L0  published target + paper grouped CV (Track R)            -> next to paper Table 3
    L1  published target + purged grouped CV
    L2  true 24-h target (Track M data) + purged grouped CV
    L3  true 24-h target + option-C split, scored on validation   (Track M)
    test: Adamo trained on train+val, scored once on the in-season test and the dry-down test

Stages:
    python -m src.models.ladder --config configs/phase1.yaml --stage ladder
    python -m src.models.ladder --config configs/phase1.yaml --stage test     (only once; guarded)
"""
from __future__ import annotations

import argparse
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.data.audit import df_to_markdown
from src.data.load import feature_sets, load_events, load_published, season_end
from src.data.split import block_groups, load_trackm, purge_train
from src.evaluation.metrics import METRICS, regression_and_class_metrics
from src.evaluation.runlog import append_results, append_test_log, test_already_logged
from src.features.trackm import agronomic_class
from src.models.adamo import make_adamo, persistence, water_pdp
from src.utils import load_config, set_seeds

warnings.filterwarnings("ignore", message="The least populated class")
SUBSETS = ["all", "in_season", "dry"]
MODELS = ["adamo_xgb", "persistence"]


# --------------------------------------------------------------------------------------
# Data per level
# --------------------------------------------------------------------------------------


def track_r(cfg: dict, s: int, events: pd.DataFrame, feats: list[str]) -> dict:
    """Published file as-is. Information interval of row i: ts[i-23] .. ts[i+143] (row windows)."""
    d = load_published(cfg, s)
    n = len(d)
    ts = d["ts"].to_numpy()
    i = np.arange(n)
    pr, hr = cfg["cv"]["past_rows_trackR"], cfg["cv"]["horizon_rows_trackR"]
    return {"df": d, "X": d[feats], "y": d["target_mean_24h"].to_numpy(float), "ts": d["ts"],
            "info_start": ts[np.clip(i - (pr - 1), 0, n - 1)], "info_end": ts[np.clip(i + hr - 1, 0, n - 1)],
            "in_season": (d["ts"] <= season_end(cfg, events, s)).to_numpy()}


def track_m(cfg: dict, s: int, feats: list[str]) -> dict:
    """Track M rows. Information interval: t - 4 h .. max(target time, t + 24 h) + one bin."""
    d = load_trackm(cfg, s)
    step = pd.Timedelta(minutes=cfg["sampling_minutes"])
    start = d["ts"] - pd.Timedelta(hours=cfg["past_water_hours"])
    end = np.maximum(d["target_ts"], d["ts"] + pd.Timedelta(hours=cfg["horizon_hours"])) + step
    return {"df": d, "X": d[feats], "y": d["target_24h"].to_numpy(float), "ts": d["ts"],
            "info_start": start.to_numpy(), "info_end": pd.Series(end).to_numpy(),
            "in_season": d["in_season"].to_numpy(bool)}


def subset_metrics(y: np.ndarray, p: np.ndarray, in_season: np.ndarray, th: dict) -> dict[str, dict]:
    out = {"all": regression_and_class_metrics(y, p, th),
           "in_season": regression_and_class_metrics(y[in_season], p[in_season], th),
           "dry": regression_and_class_metrics(y[~in_season], p[~in_season], th)}
    return out


# --------------------------------------------------------------------------------------
# Grouped CV (L0-L2)
# --------------------------------------------------------------------------------------


def run_cv(cfg: dict, level: str, data: dict, s: int, feats: list[str], purge: bool,
           fold_rows: list[dict]) -> tuple[list[dict], dict]:
    """Grouped CV for all seeds. Returns result rows and the OOF predictions of every seed."""
    th = cfg["thresholds"][s]
    X, y, ts = data["X"], data["y"], data["ts"].to_numpy()
    groups = block_groups(data["ts"], cfg["cv"]["block_days"])
    ycls = agronomic_class(y, th)
    rows, oofs = [], {}
    for seed in cfg["seeds"]:
        sgkf = StratifiedGroupKFold(n_splits=cfg["cv"]["n_splits"], shuffle=True, random_state=seed)
        oof = np.full(len(y), np.nan)
        purged_share = []
        for k, (tr, te) in enumerate(sgkf.split(X, ycls, groups)):
            n_tr = len(tr)
            if purge:
                tr = purge_train(tr, te, groups, ts, data["info_start"], data["info_end"])
            purged_share.append(1 - len(tr) / n_tr)
            m = make_adamo(cfg, feats, seed)
            m.fit(X.iloc[tr], y[tr])
            oof[te] = m.predict(X.iloc[te])
            fold_rows.append({"level": level, "sector": s, "seed": seed, "fold": k, "train_rows_before_purge": n_tr,
                              "train_rows": len(tr), "test_rows": len(te),
                              "test_from": data["ts"].iloc[te].min(), "test_to": data["ts"].iloc[te].max()})
            fm = regression_and_class_metrics(y[te], oof[te], th)
            rows.append({"level": level, "model": "adamo_xgb", "sector": s, "seed": seed, "eval": f"cv_fold{k}",
                         "subset": "all"} | fm)
        oofs[seed] = oof
        preds = {"adamo_xgb": oof, "persistence": persistence(data["df"])}
        for model, p in preds.items():
            for sub, mt in subset_metrics(y, p, data["in_season"], th).items():
                rows.append({"level": level, "model": model, "sector": s, "seed": seed, "eval": "cv_oof_pooled",
                             "subset": sub, "purged_train_share": float(np.mean(purged_share))} | mt)
    return rows, oofs


# --------------------------------------------------------------------------------------
# Option C (L3) and test
# --------------------------------------------------------------------------------------


def assignments(cfg: dict) -> pd.DataFrame:
    return pd.read_csv(cfg["paths"]["splits_dir"] / "trackM_split_assignments.csv", parse_dates=["ts", "target_ts"])


def run_l3(cfg: dict, s: int, feats: list[str], asg: pd.DataFrame) -> tuple[list[dict], dict]:
    data = track_m(cfg, s, feats)
    a = asg[asg["sector"] == s].set_index("ts")["split"].reindex(data["ts"]).to_numpy()
    th = cfg["thresholds"][s]
    tr, va = a == "train", a == "val"
    rows, preds_out = [], []
    for seed in cfg["seeds"]:
        m = make_adamo(cfg, feats, seed)
        m.fit(data["X"][tr], data["y"][tr])
        preds = {"adamo_xgb": m.predict(data["X"][va]), "persistence": persistence(data["df"][va])}
        for model, p in preds.items():
            rows.append({"level": "L3", "model": model, "sector": s, "seed": seed, "eval": "val", "subset": "in_season"}
                        | regression_and_class_metrics(data["y"][va], p, th))
        preds_out.append(pd.DataFrame({"sector": s, "seed": seed, "ts": data["ts"][va].values, "y": data["y"][va],
                                       "adamo_xgb": preds["adamo_xgb"], "persistence": preds["persistence"]}))
    return rows, pd.concat(preds_out)


def run_test(cfg: dict, feats: list[str]) -> None:
    """The single Phase-1 test evaluation (rule 2): Adamo only, train+val -> test and test_dry."""
    P = cfg["paths"]
    tag = cfg["test_phase_tag"]
    if test_already_logged(P["test_log_csv"], tag):
        sys.exit(f"Refusing: a '{tag}' test evaluation is already in {P['test_log_csv']}. Rule 2 allows one.")
    asg = assignments(cfg)
    import json
    meta = json.loads((P["splits_dir"] / "trackM_split.json").read_text(encoding="utf-8"))
    gap = pd.Timedelta(hours=cfg["split"]["gap_hours"])
    seed = cfg["seed"]
    log_rows, pred_rows, all_pred = [], [], {"test": [], "test_dry": []}
    for s in cfg["sectors"]:
        data = track_m(cfg, s, feats)
        a = asg[asg["sector"] == s].set_index("ts")["split"].reindex(data["ts"]).to_numpy()
        cut2 = pd.Timestamp(meta[str(s)]["cut2"])
        ts, tts = data["ts"], data["df"]["target_ts"]
        trval = (np.isin(a, ["train", "val", "gap"]) & (ts < cut2 - gap) & (tts < cut2)).to_numpy()
        m = make_adamo(cfg, feats, seed)
        m.fit(data["X"][trval], data["y"][trval])
        th = cfg["thresholds"][s]
        for split in ("test", "test_dry"):
            sel = a == split
            if sel.sum() == 0:
                continue
            p = m.predict(data["X"][sel])
            mt = regression_and_class_metrics(data["y"][sel], p, th)
            log_rows.append({"phase_tag": tag, "model": "adamo_xgb", "track": "M", "feature_set": "F0",
                             "test_set": split, "sector": s, "train_rows": int(trval.sum()), "seed": seed} | mt)
            all_pred[split].append((data["y"][sel], p, s))
            pred_rows.append(pd.DataFrame({"sector": s, "ts": ts[sel].values, "split": split,
                                           "y_true": data["y"][sel], "y_pred_adamo": p}))
    for split, lst in all_pred.items():
        yt = np.concatenate([x[0] for x in lst])
        yp = np.concatenate([x[1] for x in lst])
        # pooled classes use each row's own sector thresholds
        ct = np.concatenate([agronomic_class(x[0], cfg["thresholds"][x[2]]) for x in lst])
        cpp = np.concatenate([agronomic_class(x[1], cfg["thresholds"][x[2]]) for x in lst])
        mt = pooled_metrics(yt, yp, ct, cpp)
        log_rows.append({"phase_tag": tag, "model": "adamo_xgb", "track": "M", "feature_set": "F0",
                         "test_set": split, "sector": "all", "seed": seed} | mt)
    append_test_log(P["test_log_csv"], log_rows, cfg["config_file"])
    pd.concat(pred_rows).to_csv(P["processed_dir"] / "phase1_adamo_test_predictions.csv", index=False)
    print(pd.DataFrame(log_rows).to_string())


def pooled_metrics(yt: np.ndarray, yp: np.ndarray, ct: np.ndarray, cp: np.ndarray) -> dict:
    """Metrics over rows from several sectors (classes already mapped per sector)."""
    from sklearn.metrics import accuracy_score, f1_score
    th_dummy = {"PWP": -1e9, "MADP": -1e9, "FC": 1e9, "SP": 1e9}
    m = regression_and_class_metrics(yt, yp, th_dummy)
    m["F1_macro"] = float(f1_score(ct, cp, average="macro", labels=np.union1d(ct, cp), zero_division=0))
    m["Accuracy"] = float(accuracy_score(ct, cp))
    return m


# --------------------------------------------------------------------------------------
# Tables and figures
# --------------------------------------------------------------------------------------


def summarise(res: pd.DataFrame) -> pd.DataFrame:
    """Mean and std over seeds of the pooled OOF (L0-L2) or validation (L3) metrics."""
    main = res[((res["eval"] == "cv_oof_pooled") | (res["eval"] == "val"))]
    agg = main.groupby(["level", "model", "sector", "subset"])[METRICS].agg(["mean", "std"])
    agg.columns = [f"{a}_{b}" for a, b in agg.columns]
    return agg.reset_index()


def ladder_table(summ: pd.DataFrame, cfg: dict, test: pd.DataFrame | None) -> pd.DataFrame:
    rows = []
    sub = summ[((summ["level"] != "L3") & (summ["subset"] == "all")) | (summ["level"] == "L3")]
    for _, r in sub.sort_values(["level", "sector", "model"], key=lambda c: c.astype(str)).iterrows():
        rec = {"level": r["level"], "eval": "CV OOF (all rows)" if r["level"] != "L3" else "validation",
               "sector": r["sector"], "model": r["model"]}
        for k in ["MAE", "RMSE", "R2", "F1_macro", "Accuracy"]:
            sd = r[f"{k}_std"]
            rec[k] = f"{r[f'{k}_mean']:.3f} ± {0.0 if np.isnan(sd) else sd:.3f}"
        rec["n"] = int(r["n_mean"])
        if r["level"] == "L0" and r["model"] == "adamo_xgb" and r["sector"] != "all":
            t3 = cfg["paper_table3"][int(r["sector"])]
            rec["paper Table 3 (MAE / R2 / F1 / Acc)"] = f"{t3['MAE']} / {t3['R2']} / {t3['F1_macro']} / {t3['Accuracy']}"
        rows.append(rec)
    if test is not None:
        for _, r in test.iterrows():
            rows.append({"level": "L3", "eval": f"TEST ({r['test_set']})", "sector": r["sector"], "model": r["model"],
                         **{k: f"{r[k]:.3f}" for k in ["MAE", "RMSE", "R2", "F1_macro", "Accuracy"]}, "n": int(r["n"])})
    return pd.DataFrame(rows)


def ladder_figure(cfg: dict, summ: pd.DataFrame) -> None:
    from src.viz import style
    import matplotlib.pyplot as plt

    style.apply_style()
    levels = ["L0", "L1", "L2", "L3"]
    panels = list(cfg["sectors"]) + ["all"]
    fig, axes = plt.subplots(1, len(panels), figsize=(15, 3.6), sharey=False)
    colors = {"adamo_xgb": style.CATEGORICAL[0], "persistence": style.CATEGORICAL[1]}
    labels = {"adamo_xgb": "Adamo (XGBoost)", "persistence": "Persistence"}
    for ax, s in zip(axes, panels):
        for j, model in enumerate(MODELS):
            d = summ[(summ["model"] == model) & (summ["sector"].astype(str) == str(s))
                     & (((summ["level"] != "L3") & (summ["subset"] == "all")) | (summ["level"] == "L3"))]
            d = d.set_index("level").reindex(levels)
            x = np.arange(len(levels)) + (j - 0.5) * 0.12
            ax.errorbar(x, d["MAE_mean"], yerr=d["MAE_std"].fillna(0), marker="o", ms=5, lw=1.5, capsize=3,
                        color=colors[model], label=labels[model])
        if s != "all":
            ax.scatter([-0.25], [cfg["paper_table3"][s]["MAE"]], marker="D", s=30, color=style.INK, zorder=5,
                       label="Paper Table 3")
        ax.axvline(1.5, color=style.AXIS, lw=0.8, ls=":")
        ax.set_xticks(range(len(levels)))
        ax.set_xticklabels(levels)
        ax.set_title(f"Sector {s}" if s != "all" else "All sectors (pooled rows)", loc="left")
        ax.set_ylim(bottom=0)
    axes[0].set_ylabel("MAE (% VWC)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.08))
    fig.text(0.5, -0.06, "L0 paper CV · L1 purged CV (both: published row-window mean target) | "
             "L2 purged CV · L3 option-C validation (both: true 24-h point target). Error bars: std over 5 fold seeds.",
             ha="center", fontsize=8, color=style.INK_2)
    fig.tight_layout()
    style.save(fig, cfg["paths"]["figures_dir"] / "phase1_ladder_mae", dpi=cfg["figure_dpi"], pdf=True)


def pdp_figure(cfg: dict, feats: list[str], events: pd.DataFrame, asg: pd.DataFrame) -> pd.DataFrame:
    """Predicted moisture vs planned water, per sector: monotone (Adamo) vs unconstrained diagnostic."""
    from src.viz import style
    import matplotlib.pyplot as plt

    style.apply_style()
    rng = np.random.default_rng(cfg["seed"])
    S = cfg["sectors"]
    fig, axes = plt.subplots(2, len(S), figsize=(15, 6.2))
    recs = []
    for i, track in enumerate(["R (L0 data, all rows)", "M (L3 train rows)"]):
        for j, s in enumerate(S):
            if i == 0:
                data = track_r(cfg, s, events, feats)
                mask = np.ones(len(data["y"]), bool)
            else:
                data = track_m(cfg, s, feats)
                a = asg[asg["sector"] == s].set_index("ts")["split"].reindex(data["ts"]).to_numpy()
                mask = a == "train"
            X, y = data["X"][mask], data["y"][mask]
            w = X["water_vol_to_24h"]
            grid = np.linspace(0, np.nanpercentile(w, 99), cfg["pdp_grid_points"])
            sample = X.iloc[rng.choice(len(X), size=min(len(X), cfg["pdp_max_rows"]), replace=False)]
            ax = axes[i, j]
            for mono, col, lab in ((True, style.CATEGORICAL[0], "Adamo (monotone +1)"),
                                   (False, style.CATEGORICAL[1], "XGBoost, no constraint (diagnostic)")):
                m = make_adamo(cfg, feats, cfg["seed"], monotone=mono).fit(X, y)
                pd_ = water_pdp(m, sample, grid)
                ax.plot(grid, pd_, color=col, lw=2, label=lab)
                recs.append({"track": track, "sector": s, "model": lab, "pdp_at_0": pd_[0], "pdp_at_max": pd_[-1],
                             "max_decrease_along_curve": float(np.max(np.maximum.accumulate(pd_) - pd_)),
                             "non_decreasing": bool(np.all(np.diff(pd_) >= -1e-9)), "water_max_L": grid[-1]})
            ax.set_title(f"Track {track.split()[0]}, sector {s}", loc="left", fontsize=10)
            ax.set_xlabel("water_vol_to_24h (L)")
        axes[i, 0].set_ylabel("Mean predicted\nmoisture (% VWC)")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.03))
    fig.text(0.5, -0.02, "Partial dependence on planned water. Top: Track R target (row-window mean), S5 litres at 1.1 L/min as "
             "published. Bottom: Track M target (moisture at t + 24 h), S5 at 0.4 L/min.", ha="center", fontsize=8,
             color=style.INK_2)
    fig.tight_layout()
    style.save(fig, cfg["paths"]["figures_dir"] / "phase1_water_pdp", dpi=cfg["figure_dpi"], pdf=True)
    return pd.DataFrame(recs)


# --------------------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------------------


def run_ladder(cfg: dict, feats: list[str]) -> None:
    P = cfg["paths"]
    events = load_events(cfg)
    asg = assignments(cfg)
    all_rows, fold_rows, oof_store, l3_preds = [], [], [], []
    t0 = time.time()
    for s in cfg["sectors"]:
        dr = track_r(cfg, s, events, feats)
        dm = track_m(cfg, s, feats)
        for level, data, purge in (("L0", dr, False), ("L1", dr, True), ("L2", dm, True)):
            rows, oofs = run_cv(cfg, level, data, s, feats, purge, fold_rows)
            all_rows += rows
            oof_store.append(pd.DataFrame({"level": level, "sector": s, "ts": data["ts"], "y": data["y"],
                                           "in_season": data["in_season"],
                                           "persistence": persistence(data["df"]),
                                           **{f"adamo_seed{k}": v for k, v in oofs.items()}}))
            print(f"  {level} sector {s} done ({time.time() - t0:.0f} s)")
        rows, vp = run_l3(cfg, s, feats, asg)
        all_rows += rows
        l3_preds.append(vp)
    oof = pd.concat(oof_store, ignore_index=True)
    oof.to_csv(P["interim_dir"] / "phase1_oof_predictions.csv", index=False)
    # pooled over sectors ("all") for L0-L2 OOF, per seed
    for level in ("L0", "L1", "L2"):
        o = oof[oof["level"] == level]
        ct_all = np.concatenate([agronomic_class(g["y"], cfg["thresholds"][s]) for s, g in o.groupby("sector")])
        yt = np.concatenate([g["y"].to_numpy() for _, g in o.groupby("sector")])
        ins = np.concatenate([g["in_season"].to_numpy(bool) for _, g in o.groupby("sector")])
        for seed in cfg["seeds"]:
            for model, col in (("adamo_xgb", f"adamo_seed{seed}"), ("persistence", "persistence")):
                yp = np.concatenate([g[col].to_numpy() for _, g in o.groupby("sector")])
                cp = np.concatenate([agronomic_class(g[col], cfg["thresholds"][s]) for s, g in o.groupby("sector")])
                for sub, msk in (("all", np.ones_like(ins)), ("in_season", ins), ("dry", ~ins)):
                    all_rows.append({"level": level, "model": model, "sector": "all", "seed": seed,
                                     "eval": "cv_oof_pooled", "subset": sub}
                                    | pooled_metrics(yt[msk], yp[msk], ct_all[msk], cp[msk]))
    # pooled L3 validation (rows of all sectors, classes mapped with each row's sector thresholds)
    l3 = pd.concat(l3_preds, ignore_index=True)
    l3.to_csv(P["interim_dir"] / "phase1_l3_val_predictions.csv", index=False)
    for seed, g in l3.groupby("seed"):
        ct = np.concatenate([agronomic_class(h["y"], cfg["thresholds"][s]) for s, h in g.groupby("sector")])
        yt = np.concatenate([h["y"].to_numpy() for _, h in g.groupby("sector")])
        for model in MODELS:
            yp = np.concatenate([h[model].to_numpy() for _, h in g.groupby("sector")])
            cp = np.concatenate([agronomic_class(h[model], cfg["thresholds"][s]) for s, h in g.groupby("sector")])
            all_rows.append({"level": "L3", "model": model, "sector": "all", "seed": seed, "eval": "val",
                             "subset": "in_season"} | pooled_metrics(yt, yp, ct, cp))
    res = pd.DataFrame(all_rows)
    res["track"] = np.where(res["level"].isin(["L0", "L1"]), "R", "M")
    res["feature_set"] = "F0"
    res["variant"] = "A_per_sector"
    res["split"] = res["level"].map({"L0": "paper_sgkf_3day", "L1": "purged_sgkf_3day",
                                     "L2": "purged_sgkf_3day", "L3": "optionC"})
    res.insert(0, "run_id", [f"p1-{r.level}-{r.model}-s{r.sector}-seed{r.seed}-{r.eval}-{r.subset}"
                             for r in res.itertuples()])
    append_results(P["results_csv"], res.to_dict("records"), cfg["config_file"])
    pd.DataFrame(fold_rows).to_csv(P["splits_dir"] / "ladder_cv_folds.csv", index=False)

    summ = summarise(res)
    summ.to_csv(P["tables_dir"] / "phase1_ladder_summary_long.csv", index=False)
    ladder_figure(cfg, summ)
    pdp = pdp_figure(cfg, feats, events, asg)
    pdp.to_csv(P["tables_dir"] / "phase1_water_pdp.csv", index=False)
    print(f"ladder done in {time.time() - t0:.0f} s")


def write_tables(cfg: dict) -> None:
    """Build phase1_ladder.{csv,md}, R² season table, purge table, reproduction table from logs."""
    P = cfg["paths"]
    summ = pd.read_csv(P["tables_dir"] / "phase1_ladder_summary_long.csv")
    test = None
    if P["test_log_csv"].exists():
        tl = pd.read_csv(P["test_log_csv"])
        test = tl[tl["phase_tag"] == cfg["test_phase_tag"]]
    lt = ladder_table(summ, cfg, test)
    lt.to_csv(P["tables_dir"] / "phase1_ladder.csv", index=False)

    r2 = summ[summ["level"].isin(["L0", "L1", "L2"])].pivot_table(
        index=["level", "sector", "model"], columns="subset", values="R2_mean").reset_index()
    r2 = r2[["level", "sector", "model", "all", "in_season", "dry"]].round(3)
    r2.to_csv(P["tables_dir"] / "phase1_r2_season.csv", index=False)

    res = pd.read_csv(P["results_csv"])
    res = res[res["run_id"].str.startswith("p1-")]
    pur = res[(res["eval"] == "cv_oof_pooled") & (res["subset"] == "all") & (res["model"] == "adamo_xgb")
              & (res["sector"].astype(str) != "all")].groupby(["level", "sector"])["purged_train_share"].mean().unstack(0)
    pur = (100 * pur).round(1).reset_index()

    rep = []
    l0 = summ[(summ["level"] == "L0") & (summ["model"] == "adamo_xgb") & (summ["subset"] == "all")]
    # R-22: per seed, the CV mean = mean of the 5 fold scores; then mean ± std across the 5 seeds
    folds = res[(res["level"] == "L0") & (res["model"] == "adamo_xgb") & (res["subset"] == "all")
                & res["eval"].astype(str).str.startswith("cv_fold")]
    seed_cv = folds.groupby(["sector", "seed"])[["MAE", "R2", "F1_macro", "Accuracy"]].mean()
    for s in cfg["sectors"]:
        r = l0[l0["sector"].astype(str) == str(s)].iloc[0]
        sc = seed_cv.loc[[i for i in seed_cv.index if str(i[0]) == str(s)]]
        for k in ["MAE", "R2", "F1_macro", "Accuracy"]:
            paper = cfg["paper_table3"][s][k]
            ours = r[f"{k}_mean"]
            m, sd = sc[k].mean(), sc[k].std(ddof=1)
            rep.append({"sector": s, "metric": k, "paper (Table 3, p. 11)": paper,
                        "ours: mean ± std of 5 seed-level CV means (R-22)": f"{m:.3f} ± {sd:.3f}",
                        "difference % (R-22)": round(100 * (m - paper) / paper, 1),
                        "ours: pooled out-of-fold, mean ± std over 5 seeds (A-07)": f"{ours:.3f} ± {r[f'{k}_std']:.3f}",
                        "difference % (pooled)": round(100 * (ours - paper) / paper, 1)})
    rep = pd.DataFrame(rep)
    rep.to_csv(P["tables_dir"] / "phase1_reproduction.csv", index=False)

    # per-fold spread of the L0 Adamo metrics (25 folds = 5 folds x 5 seeds) vs the paper value
    fo = res[(res["level"] == "L0") & (res["model"] == "adamo_xgb") & (res["subset"] == "all")
             & res["eval"].astype(str).str.startswith("cv_fold")]
    spread = []
    for s in cfg["sectors"]:
        g = fo[fo["sector"].astype(str) == str(s)]
        for k in ["MAE", "R2", "F1_macro", "Accuracy"]:
            paper = cfg["paper_table3"][s][k]
            lo, hi = g[k].min(), g[k].max()
            spread.append({"sector": s, "metric": k, "paper": paper, "n_folds": len(g),
                           "fold_min": round(lo, 3), "fold_mean": round(g[k].mean(), 3), "fold_max": round(hi, 3),
                           "paper_inside_fold_range": bool(lo <= paper <= hi)})
    spread = pd.DataFrame(spread)
    spread.to_csv(P["tables_dir"] / "phase1_L0_fold_spread.csv", index=False)
    pdp = pd.read_csv(P["tables_dir"] / "phase1_water_pdp.csv")

    md = ["# Phase 1 ladder (generated by src/models/ladder.py from reports/results.csv and reports/test_log.csv)\n",
          "L0–L2: pooled out-of-fold metrics over all rows, mean ± std over 5 fold-assignment seeds. "
          "L3: validation split. Test rows: single evaluation of Adamo trained on train+val (seed 42). "
          "MAE/RMSE in % VWC. L0–L1 target = published row-window mean; L2–L3 target = moisture at t + 24 h.\n",
          df_to_markdown(lt), "\n## R² on in-season rows, dry-down rows and all rows (season-vs-plateau test)\n",
          df_to_markdown(r2), "\n## Share of training rows removed by purging (% , mean over folds and seeds)\n",
          df_to_markdown(pur), "\n## Water-response partial dependence (phase1_water_pdp.png)\n", df_to_markdown(pdp.round(3)), "\n"]
    (P["tables_dir"] / "phase1_ladder.md").write_text("\n".join(md), encoding="utf-8")
    r08 = ("**R-08: Adamo's f_s is a regressor** (XGBoost regression of soil moisture; p. 8, Sec. 4.3: \"training f_s "
           "as a regressor rather than a classifier is a structural requirement of the EDML paradigm\"). MAE and R² are computed on its "
           "continuous prediction vs the target; F1-macro and Accuracy are computed after mapping both the "
           "prediction and the target to the five Table-2 classes (left-closed intervals, A-08). "
           "Primary metric = MAE on Track M (D-07).\n\n")
    note = ("**Approximate reproduction** (R-22). The main comparison column is the mean ± std across the 5 "
            "seed-level CV means (each seed: mean of its 5 fold scores). Difference % = (ours − paper) / paper. "
            "Gaps above 10 % are expected at L0 (R-11); each is explained per sector in reports/PHASE1_REPORT.md §3. "
            "The pooled out-of-fold column (A-07) is kept for continuity with Checkpoint 1.\n\n")
    n_in = int(spread["paper_inside_fold_range"].sum())
    (P["tables_dir"] / "phase1_reproduction.md").write_text(
        "# Phase 1 reproduction of paper Table 3 (L0, Track R)\n\n" + r08 + note + df_to_markdown(rep)
        + f"\n\n## Secondary note: per-fold spread (5 folds × 5 seeds)\n\n{n_in} of {len(spread)} paper values lie "
        "inside the range of our 25 individual fold scores.\n\n"
        + df_to_markdown(spread) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(rep.to_string())


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase1.yaml")
    ap.add_argument("--stage", choices=["ladder", "test", "tables"], required=True)
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    set_seeds(cfg["seed"])
    feats = feature_sets(cfg)["F0"]
    if args.stage == "ladder":
        run_ladder(cfg, feats)
    elif args.stage == "test":
        run_test(cfg, feats)
    write_tables(cfg)


if __name__ == "__main__":
    main()
