"""Phase 4 tables and figure from the cached nested-CV units (R-45, R-46; DECISIONS D-41 ... D-43).

Outputs:
    reports/tables/phase4_screen.{csv,md}     every screened configuration (seed 42, 10 trials) + references
    reports/tables/phase4_trackR.{csv,md}     L0 and L1: paper Table 3 · reproduction · finalists (mean ± std),
                                              paired "better" (all 5 seeds), sectors won per metric
    reports/tables/phase4_repro_check.csv     Phase 4 reproduction vs the Phase 1 L0 numbers (must be equal)
    reports/tables/phase4_trackR_paired.csv   per level x finalist x sector x seed x metric: finalist − reproduction
    reports/tables/phase4_trackR_L1_robustness.csv   L0 vs L1 margins for the configurations run under L1 (R-46)
    reports/tables/phase4_4b_runs.csv          R-51 chain: tasks, reused tasks, wall and CPU time, cap hits per step
    reports/figures/phase4_trackR_mae.{png,pdf}

Usage:
    python -m src.models.phase4 --config configs/phase4.yaml --stage tables
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.models.phase4 import HIGHER_BETTER, METRICS4, PERSIST, REPRO, finalists, read_tasks

# Checkpoint 4b (member's request): RMSE is shown next to the paper's four metrics; MAE stays primary (R-42)
METRICS5 = ["MAE", "RMSE", "R2", "F1_macro", "Accuracy"]
HIGHER5 = HIGHER_BETTER | {"RMSE": False}


def load_level(cfg: dict, level: str) -> pd.DataFrame:
    """Seed-level CV means (mean of the outer-fold scores, R-22) of every complete (configuration, sector,
    seed) of a level, from tasks.jsonl; as ``phase4.unit_rows`` plus RMSE."""
    t = read_tasks(cfg, level)
    if t.empty:
        return t
    g = t.groupby(["level", "algo", "target", "fs", "sector", "seed"])
    out = g[METRICS5].mean()
    out["n_folds"] = g.size()
    out["n_trials_mean"] = g["n_trials"].mean()
    out["time_s"] = g["time_s"].sum()
    out = out[out["n_folds"] == cfg["cv"]["n_splits"]].reset_index()
    if level == "L1" and not (out["algo"] == PERSIST).any():          # R-53: persistence floor row at L1
        out = pd.concat([out, persistence_units(cfg, level)], ignore_index=True)
    return out


def persistence_fold_rows(cfg: dict, level: str) -> pd.DataFrame:
    """R-53: persistence (ŷ = soil_moisture(t), no training) scored per (sector, seed, outer fold) on the
    **recorded** outer test folds of ``level``: the test indices saved with the reproduction's tasks."""
    from src.evaluation.metrics import regression_and_class_metrics
    from src.models.phase4 import _data, stage_dir, task_key
    rows = []
    for s in cfg["sectors"]:
        d = _data(cfg, s, "F0")
        sm = d["df"]["soil_moisture"].to_numpy(float)
        for seed in cfg["seeds"]:
            for f in range(cfg["cv"]["n_splits"]):
                k = task_key({"algo": REPRO, "target": "level", "fs": "F0", "s": s, "seed": seed, "fold": f})
                te = np.load(stage_dir(cfg, level) / "pred" / f"{k}.npz")["te"]
                rows.append({"level": level, "algo": PERSIST, "target": "level", "fs": "F0", "sector": s, "seed": seed,
                             "fold": f, **regression_and_class_metrics(d["y"][te], sm[te], cfg["thresholds"][s])})
    return pd.DataFrame(rows)


def persistence_units(cfg: dict, level: str) -> pd.DataFrame:
    """Seed-level CV means of ``persistence_fold_rows`` (same aggregation as ``load_level``)."""
    r = persistence_fold_rows(cfg, level)
    g = r.groupby(["level", "algo", "target", "fs", "sector", "seed"])
    out = g[METRICS5].mean()
    out["n_folds"] = g.size()
    out["n_trials_mean"] = 0.0
    out["time_s"] = 0.0
    return out.reset_index()


def persistence_check(cfg: dict) -> pd.DataFrame:
    """R-53 cross-checks of the computed persistence.

    (1) Per (sector, seed, fold), against the recorded Phase 4 L0 persistence tasks.
    (2) Phase 1 logged persistence only as pooled out-of-fold rows per (sector, seed) (`eval = cv_oof_pooled`).
    The 5 recorded test folds partition the sector's rows (phase4_4b_audit), so the pooled out-of-fold
    persistence = the metrics over all rows; this is compared with the Phase 1 rows at L0 and L1.
    """
    from src.evaluation.metrics import regression_and_class_metrics
    from src.models.phase4 import _data
    res = pd.read_csv(cfg["paths"]["results_csv"], low_memory=False)
    rec = read_tasks(cfg, "L0")
    rec = rec[rec["algo"] == PERSIST].set_index(["sector", "seed", "fold"])
    c = persistence_fold_rows(cfg, "L0").set_index(["sector", "seed", "fold"])
    ref = rec.reindex(c.index)
    out = [{"level": "L0", "reference": "Phase 4 L0 recorded persistence tasks, per fold",
            "compared": int(ref["MAE"].notna().sum()),
            **{f"max_abs_diff_{m}": float((c[m] - ref[m]).abs().max()) for m in METRICS4}}]
    allrows = {}
    for s in cfg["sectors"]:
        d = _data(cfg, s, "F0")
        allrows[s] = regression_and_class_metrics(d["y"], d["df"]["soil_moisture"].to_numpy(float), cfg["thresholds"][s])
    for level in ("L0", "L1"):
        p1 = res[(res["level"] == level) & (res["model"] == "persistence") & (res["subset"] == "all")
                 & (res["eval"] == "cv_oof_pooled") & res["sector"].astype(str).str.isdigit()].copy()
        p1["sector"] = p1["sector"].astype(int)
        diffs = {m: max(abs(allrows[int(r.sector)][m] - getattr(r, m)) for r in p1.itertuples()) for m in METRICS4}
        out.append({"level": level, "reference": "Phase 1 results.csv pooled out-of-fold rows, per (sector, seed)",
                    "compared": len(p1), **{f"max_abs_diff_{m}": float(v) for m, v in diffs.items()}})
    return pd.DataFrame(out)


def level_finalists(cfg: dict, r: pd.DataFrame) -> list[tuple[str, str, str]]:
    """Finalists that were run at this level (all 5 at L0; the top 2 at L1, R-49)."""
    have = set(zip(r["algo"], r["target"], r["fs"]))
    return [f for f in finalists(cfg) if f in have]


def name(algo: str, target: str, fs: str) -> str:
    if algo == REPRO:
        return "Adamo reproduction"
    if algo == PERSIST:
        return "persistence"
    return f"{algo} | {target} | {fs}"


def screen_table(cfg: dict) -> pd.DataFrame:
    """Every screened configuration (seed 42) next to the reproduction, plus the R-50 re-screen rows.

    ``rank_final`` = rank used to choose the finalists (re-screen score for re-screened configurations, R-50);
    ``rank_screen`` = rank on the screen score alone; ``r50_status`` = not capped / re-screened / under-tuned.
    """
    from src.models.phase4 import rescreen_list
    s = _screen_part(cfg, load_level(cfg, "screen"), None)
    rs = load_level(cfg, "rescreen")
    if len(rs):
        s = pd.concat([s, _screen_part(cfg, rs, load_level(cfg, "screen"))], ignore_index=True)
    lst = rescreen_list(cfg)
    st = {name(r.algo, r.target, r.fs): r.r50_status for r in lst.itertuples()}
    s["r50_status"] = [("" if c in ("Adamo reproduction", "persistence") else st.get(c.replace(RS_TAG, ""), "not capped"))
                       for c in s["configuration"]]
    cfgs = ~s["configuration"].isin(["Adamo reproduction", "persistence"])
    s["rank_screen"] = np.nan
    first = cfgs & ~s["configuration"].str.endswith(RS_TAG)
    s.loc[first, "rank_screen"] = s.loc[first, "mean_sector_MAE"].rank(method="min")
    rk = pd.read_csv(cfg["paths"]["tables_dir"] / "phase4_screen_rank.csv")
    rk["configuration"] = [name(a, t, f) + (RS_TAG if src.startswith("re-screen") else "")
                           for a, t, f, src in zip(rk["algo"], rk["target"], rk["fs"], rk["source"])]
    s = s.merge(rk[["configuration", "rank"]].rename(columns={"rank": "rank_final"}), on="configuration", how="left")
    fin = {name(*f) for f in finalists(cfg)}
    s["finalist"] = [c.replace(RS_TAG, "") in fin and not pd.isna(r) for c, r in zip(s["configuration"], s["rank_final"])]
    s = s.sort_values(["rank_final", "mean_sector_MAE"], na_position="last").reset_index(drop=True)
    front = ["rank_final", "rank_screen", "configuration", "r50_status", "finalist"]
    return s[front + [c for c in s.columns if c not in front]]


RS_TAG = " [re-screen, full 10 trials]"


def _screen_part(cfg: dict, r: pd.DataFrame, screen: pd.DataFrame | None) -> pd.DataFrame:
    """Per-configuration screening row: means over sectors, per-sector MAE and MAE minus the reproduction's
    (the reproduction comes from the screen level, seed 42, same outer folds)."""
    r = r.copy()
    r["configuration"] = [name(a, t, f) + (RS_TAG if screen is not None else "")
                          for a, t, f in zip(r["algo"], r["target"], r["fs"])]
    ref = screen if screen is not None else r
    rep = ref[ref["algo"] == REPRO].set_index("sector")["MAE"]
    w = r.pivot_table(index="configuration", columns="sector", values="MAE")
    d = w.sub(rep, axis=1)
    w.columns = [f"MAE_S{c}" for c in w.columns]
    d.columns = [f"minus_repro_S{c}" for c in d.columns]
    w = w.join(d)
    w["sectors_below_repro"] = (d < 0).sum(axis=1)
    agg = r.groupby("configuration").agg(mean_sector_MAE=("MAE", "mean"), mean_R2=("R2", "mean"),
                                         mean_F1_macro=("F1_macro", "mean"), mean_Accuracy=("Accuracy", "mean"),
                                         trials_run_mean=("n_trials_mean", "mean"), cpu_min=("time_s", "sum"))
    agg["cpu_min"] = agg["cpu_min"] / 60
    return agg.join(w).reset_index()


def trials_tables(cfg: dict, level: str, designed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Reviewer note 1: inner trials actually completed per configuration x sector (sum over the outer folds,
    against the designed number), and every task that stopped at the time cap before its designed trials."""
    t = read_tasks(cfg, level)
    t = t[~t["algo"].isin([REPRO, PERSIST])].copy()
    t["configuration"] = [name(a, g, f) for a, g, f in zip(t["algo"], t["target"], t["fs"])]
    t["designed"] = np.where(t["algo"] == "linear", 1, designed)
    t["capped"] = t["n_trials"] < t["designed"]
    g = t.groupby(["configuration", "sector"]).agg(done=("n_trials", "sum"), designed=("designed", "sum"),
                                                   capped_folds=("capped", "sum"))
    g["trials"] = [f"{int(a)}/{int(b)}" + (f" ({int(c)} capped)" if c else "") for a, b, c in
                   zip(g["done"], g["designed"], g["capped_folds"])]
    wide = g["trials"].unstack("sector")
    wide.columns = [f"trials_S{c}" for c in wide.columns]
    wide["capped_tasks"] = g["capped_folds"].groupby("configuration").sum().astype(int)
    cap = cfg["phase4"]["screen_timeout_s" if level == "screen" else "final_timeout_s"]
    lst = (t[t["capped"]][["configuration", "sector", "seed", "fold", "n_trials", "designed", "time_s"]]
           .assign(time_cap_s=cap).sort_values(["configuration", "sector", "seed", "fold"]).reset_index(drop=True))
    return wide.reset_index(), lst


def ms(v: pd.Series) -> str:
    return f"{v.mean():.3f} ± {v.std(ddof=1):.3f}"


def comparison(cfg: dict, level: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per sector x metric: paper, reproduction, each finalist (mean ± std over seeds), paired 'better'."""
    r = load_level(cfg, level)
    rep = r[r["algo"] == REPRO].set_index(["sector", "seed"])
    rows, won = [], []
    fins = level_finalists(cfg, r) + ([(PERSIST, "level", "F0")] if (r["algo"] == PERSIST).any() else [])
    for s in cfg["sectors"]:
        for m in METRICS5:
            pv = cfg["paper_table3"][s].get(m, "not stated in the paper") if level == "L0" else np.nan
            rec = {"level": level, "sector": s, "metric": m,
                   "paper Table 3 (p. 11), indicative": pv,
                   "Adamo reproduction": ms(rep.loc[s][m])}
            for f in fins:
                g = r[(r["algo"] == f[0]) & (r["target"] == f[1]) & (r["fs"] == f[2]) & (r["sector"] == s)].set_index("seed")
                nm = name(*f)
                diff = (g[m] - rep.loc[s][m].reindex(g.index))
                better = (diff > 0).all() if HIGHER5[m] else (diff < 0).all()
                rec[nm] = ms(g[m])
                rec[f"{nm}: vs reproduction"] = ("better" if better else "not better") + f" ({int((diff > 0).sum() if HIGHER5[m] else (diff < 0).sum())}/{len(diff)} seeds)"
            rows.append(rec)
    t = pd.DataFrame(rows)
    for f in fins:
        nm = name(*f)
        for m in METRICS5:
            k = t[(t["metric"] == m)][f"{nm}: vs reproduction"].str.startswith("better").sum()
            won.append({"level": level, "configuration": nm, "metric": m, "sectors_better_all_5_seeds": int(k)})
    return t, pd.DataFrame(won)


def repro_check(cfg: dict) -> pd.DataFrame:
    """Phase 4 reproduction (L0, L1) vs the Phase 1 fold rows in results.csv: seed-level CV means."""
    res = pd.read_csv(cfg["paths"]["results_csv"], low_memory=False)
    out = []
    for level in ("screen", "L0", "L1"):
        p4 = load_level(cfg, level)
        if p4.empty:
            continue
        p1_level = "L0" if level == "screen" else level            # the screen runs the L0 protocol, seed 42
        p1 = res[(res["level"] == p1_level) & (res["model"] == "adamo_xgb") & (res["subset"] == "all")
                 & res["eval"].astype(str).str.startswith("cv_fold")].copy()
        p1["sector"] = p1["sector"].astype(int)
        p1 = p1.groupby(["sector", "seed"])[METRICS4].mean()
        p4 = p4[p4["algo"] == REPRO].set_index(["sector", "seed"])[METRICS4]
        d = (p4 - p1.reindex(p4.index)).abs()
        out.append({"level": level, "units": len(p4), **{f"max_abs_diff_{m}": float(d[m].max()) for m in METRICS4}})
    return pd.DataFrame(out)


def figure(cfg: dict, levels: list[str]) -> None:
    import matplotlib.pyplot as plt
    from src.viz.style import CATEGORICAL, apply_style, save
    apply_style()
    fig, axes = plt.subplots(1, len(levels), figsize=(6 * len(levels), 4.2), sharey=True, squeeze=False)
    axes = axes[0]
    for ax, level in zip(axes, levels):
        r = load_level(cfg, level)
        r["configuration"] = [name(a, t, f) for a, t, f in zip(r["algo"], r["target"], r["fs"])]
        confs = (["Adamo reproduction"] + [name(*f) for f in level_finalists(cfg, r)]
                 + (["persistence"] if (r["algo"] == PERSIST).any() else []))
        x = np.arange(len(cfg["sectors"]))
        w = 0.8 / len(confs)
        for i, c in enumerate(confs):
            g = r[r["configuration"] == c].groupby("sector")["MAE"]
            ax.bar(x + (i - (len(confs) - 1) / 2) * w, g.mean().reindex(cfg["sectors"]), w * 0.9,
                   yerr=g.std(ddof=1).reindex(cfg["sectors"]), color=CATEGORICAL[i % len(CATEGORICAL)], label=c,
                   error_kw={"elinewidth": 0.8})
        if level == "L0":
            ax.scatter(x, [cfg["paper_table3"][s]["MAE"] for s in cfg["sectors"]], marker="D", color="black",
                       zorder=5, label="paper Table 3 (indicative)")
        ax.set_xticks(x, [f"S{s}" for s in cfg["sectors"]])
        ax.set_title({"L0": "L0: paper's CV (Track R)", "L1": "L1: purged CV, top 2 + reproduction + persistence (Track R)"}[level])
        ax.set_xlabel("Sector")
        ax.legend(fontsize=7, loc="upper left")
    axes[0].set_ylabel("MAE (% VWC), mean ± std over 5 seeds")
    save(fig, cfg["paths"]["figures_dir"] / "phase4_trackR_mae", dpi=cfg["figure_dpi"], pdf=True)


def top5_extras(cfg: dict, sc: pd.DataFrame) -> str:
    """Checkpoint 4a extras (member's instructions, 2026-12-08), all from the screening table (seed 42, L0):
    (1) per-sector MAE margin of each finalist against the reproduction; (2) feature sets of the top 5;
    (3) XGBoost decomposition: reproduction (XGB, F0, fixed paper-type hyperparameters) -> XGB F0 tuned ->
    XGB F1 tuned, so the gain from tuning and the gain from the F1 features are shown separately.
    Writes phase4_4a_top5_margins.csv and phase4_4a_xgb_decomposition.csv; returns the markdown section."""
    T, secs = cfg["paths"]["tables_dir"], cfg["sectors"]
    row = sc.set_index("configuration")
    rep = row.loc["Adamo reproduction"]
    fin = sc[sc["finalist"]].sort_values("rank_final")
    m = []
    for _, r in fin.iterrows():
        for k in secs:
            m.append({"rank_final": int(r["rank_final"]), "configuration": r["configuration"].replace(RS_TAG, ""),
                      "score_source": "re-screen" if r["configuration"].endswith(RS_TAG) else "screen",
                      "sector": k, "MAE": r[f"MAE_S{k}"], "MAE_repro": rep[f"MAE_S{k}"],
                      "margin": r[f"MAE_S{k}"] - rep[f"MAE_S{k}"],
                      "margin_pct": 100 * (r[f"MAE_S{k}"] / rep[f"MAE_S{k}"] - 1)})
    m = pd.DataFrame(m)
    m.to_csv(T / "phase4_4a_top5_margins.csv", index=False)
    wide = m.pivot_table(index=["rank_final", "configuration"], columns="sector", values=["margin", "margin_pct"])
    wide.columns = [f"{'Δ' if a == 'margin' else 'Δ%'}_S{s}" for a, s in wide.columns]
    wide = wide[[f"Δ_S{k}" for k in secs] + [f"Δ%_S{k}" for k in secs]].reset_index()
    wide["mean_Δ"] = m.groupby("rank_final")["margin"].mean().values
    wide["sectors_better"] = m.groupby("rank_final")["margin"].apply(lambda v: int((v < 0).sum())).values
    ref = pd.DataFrame([{"configuration": c, **{f"MAE_S{k}": row.loc[c, f"MAE_S{k}"] for k in secs},
                         "mean_sector_MAE": row.loc[c, "mean_sector_MAE"]}
                        for c in ("Adamo reproduction", "persistence")])

    cfgs = sc[~sc["configuration"].isin(["Adamo reproduction", "persistence"]) & sc["rank_final"].notna()]
    fs = cfgs["configuration"].str.replace(RS_TAG, "").str.split(" | ", regex=False).str[-1]
    best_f0 = cfgs[fs == "F0"].sort_values("rank_final").iloc[0]
    n_f1_lead = int((fs.loc[cfgs.sort_values("rank_final").index] == "F1").cummin().sum())

    names = {"reproduction (XGB, F0, fixed)": "Adamo reproduction", "XGB level F0, tuned": "xgb | level | F0",
             "XGB level F1, tuned": "xgb | level | F1"}
    xg = pd.DataFrame([{"model": n, **{f"MAE_S{k}": row.loc[c, f"MAE_S{k}"] for k in secs},
                        "mean_sector_MAE": row.loc[c, "mean_sector_MAE"]} for n, c in names.items()])
    a, b, c = (xg.iloc[i] for i in range(3))
    cols = [f"MAE_S{k}" for k in secs] + ["mean_sector_MAE"]
    dec = pd.DataFrame([{"step": "tuning (XGB F0 tuned − reproduction)", **(b[cols] - a[cols]).to_dict()},
                        {"step": "F1 features (XGB F1 − XGB F0, both tuned)", **(c[cols] - b[cols]).to_dict()},
                        {"step": "total (XGB F1 − reproduction)", **(c[cols] - a[cols]).to_dict()}])
    pd.concat([xg, dec.rename(columns={"step": "model"})]).to_csv(T / "phase4_4a_xgb_decomposition.csv", index=False)
    in_top5 = any(c_.replace(RS_TAG, "") == "xgb | level | F1" for c_ in fin["configuration"])
    share = float(dec.iloc[1]["mean_sector_MAE"] / dec.iloc[2]["mean_sector_MAE"]) if dec.iloc[2]["mean_sector_MAE"] else np.nan

    return "\n".join([
        "## Checkpoint 4a extras\n",
        "All numbers: screening level (L0 protocol, outer seed 42, 10 inner trials; re-screen rows for ET and RF, "
        "R-50). MAE in % VWC. Single seed: the finals (5 seeds) decide; these are screening margins only.\n",
        "### (1) Per-sector L0 margin of the top 5 against the reproduction\n",
        "Δ = finalist MAE − reproduction MAE on the same outer folds (negative = finalist better); Δ% relative "
        "to the reproduction.\n",
        df_to_markdown(wide.round(3)), "", "Reference rows (same folds):\n", df_to_markdown(ref.round(3)), "",
        "### (2) All top configurations use F1: the L1 purged check is decisive\n",
        f"- The top {n_f1_lead} configurations by `rank_final` all use **F1** (past-only moisture history and "
        "weather features, D-20 / D-39). The best F0 configuration is "
        f"`{best_f0['configuration']}` at rank {int(best_f0['rank_final'])} (mean MAE "
        f"{best_f0['mean_sector_MAE']:.3f} vs reproduction {rep['mean_sector_MAE']:.3f}).\n"
        "- Under L0, test rows sit next to training rows from the same days (3-day groups, random fold "
        "assignment; Phase 1 ladder). F1's lagged moisture and rolling windows describe exactly the stretch of "
        "series that neighbouring training rows also cover, so part of F1's advantage may be the model "
        "matching test rows to overlapping training rows (the CV leak), not better generalisation.\n"
        "- The L1 check (D-43) purges every training row whose information interval overlaps a test row's, "
        "and for F1 that interval starts at t − 26 h, so it **covers the feature windows as well as the "
        "target window**. L1 is therefore the decisive test of whether the F1 advantage is real. An advantage "
        "that holds under L0 but shrinks or disappears under L1 would point to the leak. L1 is run for the top 2 "
        "finalists and the reproduction (R-49).\n",
        "### (3) XGBoost F1: the gain comes from the features, not the algorithm\n",
        ("`xgb | level | F1` is finalist rank "
         f"{int(fin.loc[fin['configuration'].str.replace(RS_TAG, '') == 'xgb | level | F1', 'rank_final'].iloc[0])}. "
         if in_top5 else "`xgb | level | F1` is not among the finalists. ") +
        "The reproduction is itself XGBoost on F0 (xgboost defaults + the paper's monotone constraint, A-05). Tuning "
        "XGBoost on F0 changes the mean MAE by "
        f"{dec.iloc[0]['mean_sector_MAE']:+.3f}; adding the F1 features changes it by "
        f"{dec.iloc[1]['mean_sector_MAE']:+.3f} (share of the total gain: {100 * share:.0f} %). Same algorithm, "
        "so the improvement over the reproduction is a feature-set effect, and it is subject to the same L1 "
        "caveat as (2).\n",
        df_to_markdown(pd.concat([xg, dec.rename(columns={"step": "model"})]).round(3)), ""])


def paired(cfg: dict, level: str) -> pd.DataFrame:
    """R-45 paired differences: per finalist, sector, seed and metric, finalist − reproduction of the
    seed-level CV means on the same outer folds; ``better`` per seed in the metric's own direction. Rows with
    sector = "mean" hold the unweighted mean over the 5 sectors per seed (the D-41 / D-48 scale)."""
    r = load_level(cfg, level)
    rep_ = r[r["algo"] == REPRO].set_index(["sector", "seed"])
    fins = level_finalists(cfg, r) + ([(PERSIST, "level", "F0")] if (r["algo"] == PERSIST).any() else [])
    rows = []
    for f in fins:
        g = r[(r["algo"] == f[0]) & (r["target"] == f[1]) & (r["fs"] == f[2])].set_index(["sector", "seed"])
        for m in METRICS5:
            d = (g[m] - rep_[m].reindex(g.index))
            for (s, seed), v in d.items():
                rows.append({"level": level, "configuration": name(*f), "metric": m, "sector": str(s), "seed": seed,
                             "finalist": g.loc[(s, seed), m], "reproduction": rep_.loc[(s, seed), m], "diff": v,
                             "better": bool(v > 0) if HIGHER5[m] else bool(v < 0)})
            for seed, v in d.groupby(level="seed").mean().items():
                rows.append({"level": level, "configuration": name(*f), "metric": m, "sector": "mean", "seed": seed,
                             "finalist": g[m].xs(seed, level="seed").mean(),
                             "reproduction": rep_[m].xs(seed, level="seed").mean(), "diff": v,
                             "better": bool(v > 0) if HIGHER5[m] else bool(v < 0)})
    return pd.DataFrame(rows)


def paired_wide(p: pd.DataFrame, metric: str = "MAE") -> pd.DataFrame:
    """MAE difference per seed (columns) for each level × configuration × sector, with the all-5-seeds flag."""
    q = p[p["metric"] == metric]
    w = q.pivot_table(index=["level", "configuration", "sector"], columns="seed", values="diff")
    w.columns = [f"seed {c}" for c in w.columns]
    b = q.groupby(["level", "configuration", "sector"])["better"].agg(["sum", "size"])
    w["mean Δ"] = w.mean(axis=1)
    w["min Δ"] = w[[c for c in w.columns if c.startswith("seed")]].min(axis=1)
    w["max Δ"] = w[[c for c in w.columns if c.startswith("seed")]].max(axis=1)
    w["seeds better"] = [f"{int(a)}/{int(n)}" for a, n in zip(b["sum"], b["size"])]
    w["better in all 5 seeds (R-45)"] = ["yes" if a == n else "no" for a, n in zip(b["sum"], b["size"])]
    w = w.reset_index()
    order = {c: i for i, c in enumerate(dict.fromkeys(p["configuration"]))}
    w["_o"] = w["configuration"].map(order)
    w["_s"] = w["sector"].map(lambda x: 99 if x == "mean" else int(x))
    return w.sort_values(["level", "_o", "_s"]).drop(columns=["_o", "_s"]).reset_index(drop=True)


def l1_robustness(cfg: dict, p0: pd.DataFrame, p1: pd.DataFrame) -> pd.DataFrame:
    """R-46: for each configuration run under L1, its MAE and its margin over the reproduction under L0 and
    under L1, per sector and as the unweighted mean over sectors; ``retained`` = L1 margin / L0 margin
    (1 = the L0 advantage fully survives purging, 0 = it disappears, < 0 = it reverses)."""
    rows = []
    l1_confs = [c for c in dict.fromkeys(p1["configuration"]) if c != "persistence"]
    for c in l1_confs:
        for sec in [str(s) for s in cfg["sectors"]] + ["mean"]:
            a = p0[(p0["configuration"] == c) & (p0["metric"] == "MAE") & (p0["sector"] == sec)]
            b = p1[(p1["configuration"] == c) & (p1["metric"] == "MAE") & (p1["sector"] == sec)]
            d0, d1 = a["diff"].mean(), b["diff"].mean()
            rows.append({"configuration": c, "sector": sec,
                         "repro MAE L0": a["reproduction"].mean(), "MAE L0": a["finalist"].mean(), "Δ L0": d0,
                         "better all 5 seeds L0": "yes" if a["better"].all() else f"no ({int(a['better'].sum())}/5)",
                         "repro MAE L1": b["reproduction"].mean(), "MAE L1": b["finalist"].mean(), "Δ L1": d1,
                         "better all 5 seeds L1": "yes" if b["better"].all() else f"no ({int(b['better'].sum())}/5)",
                         "Δ L1 range over seeds": f"[{b['diff'].min():+.3f}, {b['diff'].max():+.3f}]",
                         "retained (Δ L1 / Δ L0)": d1 / d0 if d0 else np.nan})
    return pd.DataFrame(rows)


def run_summary(cfg: dict) -> pd.DataFrame:
    """R-51 chain bookkeeping per step: tasks expected / run / reused, wall time (chain log), CPU time (sum of
    task times), safety-cap hits (cap_hits.jsonl) and re-runs."""
    from datetime import datetime
    from src.models.phase4 import CHAIN, STAGE_LEVEL, chain_log, stage_dir, stage_tasks, task_key
    tm = {}
    for line in chain_log(cfg).read_text(encoding="utf-8").splitlines():
        ts, msg = datetime.strptime(line[:19], "%Y-%m-%d %H:%M:%S"), line[21:]
        if msg.startswith("STEP"):
            tm[(int(msg.split()[1]), "start" if msg.endswith("start") else "end")] = ts
    seen: set[tuple[str, str]] = set()          # (level, key): task keys do not contain the level
    rows = []
    for i, st in enumerate(CHAIN, 1):
        level = STAGE_LEVEL[st]
        t = read_tasks(cfg, level).set_index("key")
        keys = [task_key(x) for x in stage_tasks(cfg, st)]
        reused = [k for k in keys if (level, k) in seen]
        new = [k for k in keys if (level, k) not in seen]
        seen |= {(level, k) for k in keys}
        ch = stage_dir(cfg, level) / "cap_hits.jsonl"
        rows.append({"step": i, "stage": st, "level": level,
                     "configurations": ", ".join(sorted({name(a, g, f) for a, g, f in
                                                         zip(t.loc[keys, "algo"], t.loc[keys, "target"], t.loc[keys, "fs"])})),
                     "tasks": len(keys), "tasks_run": len(new), "tasks_reused": len(reused),
                     "start": str(tm.get((i, "start"))), "end": str(tm.get((i, "end"))),
                     "wall_h": (tm[(i, "end")] - tm[(i, "start")]).total_seconds() / 3600 if (i, "end") in tm else np.nan,
                     "cpu_h_of_tasks_run": float(t.loc[new, "time_s"].sum()) / 3600,
                     "trials_below_designed": int((t.loc[keys, "n_trials"] < t.loc[keys, "trials_designed"]).sum()),
                     "reruns": int(t.loc[keys, "rerun"].sum()),
                     "cap_hits_file_lines": len(ch.read_text(encoding="utf-8").splitlines()) if ch.exists() else 0})
    return pd.DataFrame(rows)


def by_metric(cfg: dict, levels: list[str]) -> str:
    """Compact view of ``comparison``: one table per level and metric, configurations as rows, sectors as
    columns, cells "mean ± std" over the 5 seeds; ``*`` = better than the reproduction in all 5 seeds (R-45).
    At L0 the paper's Table 3 value is the first row (indicative). Returns markdown."""
    out = ["# Phase 4 Track R: per metric, per sector (mean ± std over 5 seeds; * = better than the reproduction "
           "in all 5 seeds, paired, R-45)\n",
           "Source: `phase4_trackR.csv`. Paper row = Table 3 (p. 11), **indicative** (R-22, R-45). MAE and RMSE "
           "in % VWC; lower is better for MAE and RMSE, higher for R², F1-macro and accuracy. **Aggregation "
           "(R-55):** every cell is one sector; ± = std over the 5 seed-level CV means; nothing is averaged over "
           "sectors. Persistence (R-53) = the no-training floor; at L1 computed on the recorded L1 folds.\n"]
    for level in levels:
        t, _ = comparison(cfg, level)
        confs = [c for c in t.columns if c not in ("level", "sector", "metric", "paper Table 3 (p. 11), indicative")
                 and not c.endswith(": vs reproduction")]
        for m in METRICS5:
            q = t[t["metric"] == m].set_index("sector")
            rows = []
            if level == "L0":
                rows.append({"model": "paper Table 3 (indicative)",
                             **{f"S{s}": q.loc[s, "paper Table 3 (p. 11), indicative"] for s in cfg["sectors"]}})
            for c in confs:
                rows.append({"model": c, **{f"S{s}": q.loc[s, c] + (" *" if c != "Adamo reproduction" and
                                                                    q.loc[s, f"{c}: vs reproduction"].startswith("better") else "")
                                            for s in cfg["sectors"]}})
            out += [f"## {level}: {m}\n", df_to_markdown(pd.DataFrame(rows)), ""]
    return "\n".join(out)


def vs_persistence(cfg: dict, levels: list[str]) -> pd.DataFrame:
    """R-53: every model against persistence per level and sector: MAE (mean over 5 seeds), paired Δ =
    model − persistence per seed (mean and range over 5 seeds), better in all 5 seeds, and skill =
    1 − MAE_model / MAE_persistence (R-13 definition, on the seed means)."""
    rows = []
    for level in levels:
        r = load_level(cfg, level)
        pe = r[r["algo"] == PERSIST].set_index(["sector", "seed"])["MAE"]
        confs = [(REPRO, "level", "F0")] + level_finalists(cfg, r)
        for f in confs:
            g = r[(r["algo"] == f[0]) & (r["target"] == f[1]) & (r["fs"] == f[2])].set_index(["sector", "seed"])["MAE"]
            for s in cfg["sectors"]:
                d = g.loc[s] - pe.loc[s].reindex(g.loc[s].index)
                rows.append({"level": level, "configuration": name(*f), "sector": s, "MAE": g.loc[s].mean(),
                             "MAE persistence": pe.loc[s].mean(), "Δ vs persistence": d.mean(),
                             "range over 5 seeds": f"[{d.min():+.3f}, {d.max():+.3f}]",
                             "better than persistence in all 5 seeds": "yes" if (d < 0).all() else f"no ({int((d < 0).sum())}/5)",
                             "skill (1 − MAE/MAE_pers)": 1 - g.loc[s].mean() / pe.loc[s].mean()})
    return pd.DataFrame(rows)


def posthoc_screen(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """R-54, post hoc and descriptive (does not change the verdict).

    The screen ran **outer seed 42 only** (D-41), so a range over 5 seeds does not exist for the screened
    candidates; this table gives, per candidate, the seed-42 L0 MAE difference against the reproduction per
    sector, its unweighted mean over the 5 sectors and its range over the sectors. ET and RF use their R-50
    re-screen (the scores that chose the finalists). Returns (per-candidate table, summary, selection check);
    the selection check compares, for the 5 finalists in the L0 finals (30 trials), the margin on seed 42
    (the folds the screen chose on) with the margin on seeds 43-46 (folds not used for choosing)."""
    sc, rs = load_level(cfg, "screen"), load_level(cfg, "rescreen")
    rep = sc[sc["algo"] == REPRO].set_index("sector")["MAE"]
    rs_keys = set(zip(rs["algo"], rs["target"], rs["fs"]))
    cand = sc[~sc["algo"].isin([REPRO, PERSIST])]
    cand = pd.concat([cand[~cand.apply(lambda x: (x.algo, x.target, x.fs) in rs_keys, axis=1)], rs])
    fin = {name(*f) for f in finalists(cfg)}
    rows = []
    for (a, t, f), g in cand.groupby(["algo", "target", "fs"]):
        d = g.set_index("sector")["MAE"] - rep
        rows.append({"configuration": name(a, t, f), "feature set": f, "score source": "re-screen" if (a, t, f) in rs_keys else "screen",
                     **{f"Δ S{s}": d[s] for s in cfg["sectors"]},
                     "mean Δ (unweighted over sectors)": d.mean(), "min Δ over sectors": d.min(),
                     "max Δ over sectors": d.max(), "sectors better": int((d < 0).sum()),
                     "finalist": name(a, t, f) in fin})
    tab = pd.DataFrame(rows).sort_values("mean Δ (unweighted over sectors)").reset_index(drop=True)
    tab.insert(0, "rank", np.arange(1, len(tab) + 1))
    m = "mean Δ (unweighted over sectors)"
    summ = pd.DataFrame([{"group": grp, "candidates": len(q), "mean Δ < 0": int((q[m] < 0).sum()),
                          "better in all 5 sectors (seed 42)": int((q["sectors better"] == 5).sum()),
                          "median mean Δ": q[m].median(), "best mean Δ": q[m].min(), "worst mean Δ": q[m].max()}
                         for grp, q in (("all screened", tab), ("F0", tab[tab["feature set"] == "F0"]),
                                        ("F1", tab[tab["feature set"] == "F1"]),
                                        ("F1 excluding the 5 finalists", tab[(tab["feature set"] == "F1") & ~tab["finalist"]]))])
    p = paired(cfg, "L0")
    p = p[(p["metric"] == "MAE") & (p["sector"] == "mean") & (p["configuration"] != "persistence")]
    scr = tab.set_index("configuration")[m]
    sel = pd.DataFrame([{"configuration": c, "screen Δ seed 42 (10 trials)": scr.get(c, np.nan),
                         "finals Δ seed 42 (30 trials)": float(q.loc[q["seed"] == cfg["seed"], "diff"].iloc[0]),
                         "finals Δ seeds 43-46, mean": float(q.loc[q["seed"] != cfg["seed"], "diff"].mean()),
                         "finals Δ seeds 43-46, range": f"[{q.loc[q['seed'] != cfg['seed'], 'diff'].min():+.3f}, "
                                                        f"{q.loc[q['seed'] != cfg['seed'], 'diff'].max():+.3f}]"}
                        for c, q in p.groupby("configuration", sort=False)])
    return tab, summ, sel


def pooled_reconciliation(cfg: dict) -> pd.DataFrame:
    """R-55: the two aggregations of the reproduction's (and persistence's) MAE.

    ``unweighted`` (Phase 4 tables) = unweighted mean over the 5 sectors of the seed-level CV mean (mean of
    the 5 outer-fold MAEs), averaged over seeds. ``pooled`` (Phase 1 ladder, Checkpoint 1) = MAE of the
    out-of-fold predictions of all rows of all sectors together (row-weighted), averaged over seeds; computed
    here from the Phase 4 prediction files and compared with the Phase 1 ladder value."""
    from src.models.phase4 import _data, stage_dir, task_key
    lad = pd.read_csv(cfg["paths"]["tables_dir"] / "phase1_ladder_summary_long.csv")
    n = {s: len(_data(cfg, s, "F0")["y"]) for s in cfg["sectors"]}
    rows = []
    for level in ("L0", "L1"):
        u = load_level(cfg, level)
        for algo, lad_name in ((REPRO, "adamo_xgb"), (PERSIST, "persistence")):
            g = u[u["algo"] == algo]
            per_sector = g.groupby("sector")["MAE"].mean()
            pooled = []
            for seed in cfg["seeds"]:
                err = []
                for s in cfg["sectors"]:
                    d = _data(cfg, s, "F0")
                    for f in range(cfg["cv"]["n_splits"]):
                        k = task_key({"algo": REPRO, "target": "level", "fs": "F0", "s": s, "seed": seed, "fold": f})
                        z = np.load(stage_dir(cfg, level) / "pred" / f"{k}.npz")
                        pr = z["p"] if algo == REPRO else d["df"]["soil_moisture"].to_numpy(float)[z["te"]]
                        err.append(np.abs(pr - d["y"][z["te"]]))
                pooled.append(float(np.concatenate(err).mean()))
            ph1 = lad[(lad["level"] == level) & (lad["model"] == lad_name) & (lad["sector"].astype(str) == "all")
                      & (lad["subset"] == "all")]["MAE_mean"]
            rows.append({"level": level, "model": name(algo, "level", "F0"),
                         "unweighted mean over sectors (Phase 4 tables)": per_sector.mean(),
                         "row-weighted mean of the per-sector MAEs": float(sum(per_sector[s] * n[s] for s in n) / sum(n.values())),
                         "pooled out-of-fold, all rows (computed here)": float(np.mean(pooled)),
                         "pooled, Phase 1 ladder (Checkpoint 1)": float(ph1.iloc[0]) if len(ph1) else np.nan,
                         **{f"MAE S{s}": per_sector[s] for s in cfg["sectors"]},
                         **{f"rows S{s}": n[s] for s in cfg["sectors"]}})
    return pd.DataFrame(rows)


def write_tables(cfg: dict) -> None:
    T = cfg["paths"]["tables_dir"]
    sc = screen_table(cfg)
    tw, capped = trials_tables(cfg, "screen", cfg["phase4"]["screen_trials"])
    if len(load_level(cfg, "rescreen")):
        tw2, capped2 = trials_tables(cfg, "rescreen", cfg["phase4"]["screen_trials"])
        tw2["configuration"] = tw2["configuration"] + RS_TAG
        tw = pd.concat([tw, tw2], ignore_index=True)
    else:
        capped2 = pd.DataFrame()
    sc = sc.merge(tw, on="configuration", how="left")
    sc.to_csv(T / "phase4_screen.csv", index=False)
    capped.to_csv(T / "phase4_screen_capped.csv", index=False)
    show = ["rank_final", "rank_screen", "configuration", "r50_status", "finalist", "mean_sector_MAE"] + \
        [f"MAE_S{k}" for k in cfg["sectors"]] + [f"minus_repro_S{k}" for k in cfg["sectors"]] + \
        ["sectors_below_repro"] + [f"trials_S{k}" for k in cfg["sectors"]] + ["capped_tasks"]
    other = ["rank_final", "rank_screen", "configuration", "mean_R2", "mean_F1_macro", "mean_Accuracy",
             "trials_run_mean", "cpu_min"]
    (T / "phase4_screen.md").write_text(
        "# Phase 4 screening (Track R, L0 protocol, nested CV, outer seed 42, 10 inner trials; D-41, R-50)\n\n"
        "- **Ranking.** Configurations are ranked by `mean_sector_MAE`: the unweighted mean over sectors of the "
        "seed-42 CV-mean MAE (% VWC). The top 5 by `rank_final` go to the finals.\n"
        "- **R-50.** Capped configurations scoring within 10 % of 5th place were re-screened with the full 10 trials "
        "(rows marked *[re-screen]*). `rank_final` uses their re-screen score; `rank_screen` is the rank on the "
        "original screen alone. Other capped configurations are marked *under-tuned in screening*. Screening ranks "
        "of capped configurations depend on machine load.\n"
        "- **Columns.** `minus_repro_Sk` = configuration MAE − reproduction MAE in sector k, on the same outer "
        "folds (negative = better). `trials_Sk` = inner trials completed over the 5 outer folds / designed (10 per "
        f"fold; `linear` 1), with the number of folds stopped at the {cfg['phase4']['screen_timeout_s']} s cap.\n"
        "- **References** (no tuning): Adamo reproduction, persistence.\n\n"
        + df_to_markdown(sc[[c for c in show if c in sc.columns]].round(3)) + "\n\n"
        "## Other metrics (means over sectors) and compute\n\n"
        + df_to_markdown(sc[[c for c in other if c in sc.columns]].round(3)) + "\n\n"
        f"## Screen tasks stopped at the time cap before their designed trials ({len(capped)})\n\n"
        + (df_to_markdown(capped.round(1)) if len(capped) else "None.") + "\n\n"
        f"## Re-screen tasks stopped at the cap ({len(capped2)})\n\n"
        + (df_to_markdown(capped2.round(1)) if len(capped2) else "None.") + "\n\n"
        + top5_extras(cfg, sc) + "\n", encoding="utf-8")
    chk = repro_check(cfg)
    chk.to_csv(T / "phase4_repro_check.csv", index=False)
    print(chk.to_string())
    levels = [lv for lv in ("L0", "L1") if not load_level(cfg, lv).empty]
    if not levels:                                   # CHECKPOINT 4a: screening only (R-49)
        print(df_to_markdown(sc.round(3)))
        return
    parts, wins = [], []
    for level in levels:
        t, w = comparison(cfg, level)
        parts.append(t)
        wins.append(w)
    tab, win = pd.concat(parts), pd.concat(wins)
    tab.to_csv(T / "phase4_trackR.csv", index=False)
    win.to_csv(T / "phase4_trackR_wins.csv", index=False)
    wp = win.pivot_table(index=["level", "configuration"], columns="metric", values="sectors_better_all_5_seeds")
    wp = wp[[m for m in METRICS5 if m in wp.columns]].reset_index()
    pr = {lv: paired(cfg, lv) for lv in levels}
    pall = pd.concat(pr.values(), ignore_index=True)
    pall.to_csv(T / "phase4_trackR_paired.csv", index=False)
    pw = paired_wide(pall)
    pw.to_csv(T / "phase4_trackR_paired_MAE_wide.csv", index=False)
    rob = l1_robustness(cfg, pr["L0"], pr["L1"]) if {"L0", "L1"} <= set(levels) else pd.DataFrame()
    rob.to_csv(T / "phase4_trackR_L1_robustness.csv", index=False)
    runs = run_summary(cfg)
    runs.to_csv(T / "phase4_4b_runs.csv", index=False)
    (T / "phase4_trackR_by_metric.md").write_text(by_metric(cfg, levels), encoding="utf-8")
    pchk = persistence_check(cfg)                                     # R-53
    pchk.to_csv(T / "phase4_persistence_check.csv", index=False)
    vp = vs_persistence(cfg, levels)
    vp.to_csv(T / "phase4_trackR_vs_persistence.csv", index=False)
    ph_tab, ph_sum, ph_sel = posthoc_screen(cfg)                      # R-54
    ph_tab.to_csv(T / "phase4_posthoc_screen.csv", index=False)
    ph_sum.to_csv(T / "phase4_posthoc_screen_summary.csv", index=False)
    ph_sel.to_csv(T / "phase4_posthoc_selection.csv", index=False)
    rec = pooled_reconciliation(cfg)                                  # R-55
    rec.to_csv(T / "phase4_pooled_reconciliation.csv", index=False)
    md = ["# Phase 4: candidates vs the Adamo reproduction under the paper's protocol (Track R; R-42 ... R-47)\n",
          "Mean ± std over 5 seeds of the seed-level CV mean (mean of 5 outer-fold scores, R-22). Nested CV: "
          "hyperparameters tuned inside each outer training fold (3 inner grouped folds, 30 trials). *vs reproduction*: "
          "**better** only if the finalist beats the reproduction in all 5 seeds on the same outer folds (paired). "
          "The paper column is **indicative**: protocol details the paper does not state differ (R-22); the data are byte-identical to the public record (R-48). "
          "Brackets are the **range over 5 seeds**, never a confidence interval (R-52).\n",
          "**Aggregation (R-55).** Per-sector cells are not aggregated over sectors. Every \"mean\" over sectors "
          "in these tables is the **unweighted mean over the 5 sectors** (each sector counts once, whatever its "
          "row count; D-41, D-48), unless a column says *row-weighted* or *pooled*.¹\n",
          "**Persistence (R-53)** = ŷ = soil_moisture(t), no training: the floor row. At L0 it is the recorded "
          "Phase 4 task; at L1 it is **computed on the recorded L1 outer test folds** (the test indices saved with "
          "the reproduction's L1 tasks). Checks: " + "; ".join(
              f"{r['level']} vs {r['reference']} ({r['compared']}): max |Δ| "
              f"{max(r['max_abs_diff_' + m] for m in METRICS4):.1e}" for _, r in pchk.iterrows()) + ".\n",
          "**Caveats (R-47).** The paper's protocol has the issues found in Phase 1: a row-window target that can "
          "span far more than 24 h, a CV whose test windows leak into training (L0 → L1), and R² that mostly "
          "measures the season/plateau contrast. The Track M verdict (R-37, tag `v1.0-adamo-comparison`) remains "
          "the more reliable test.\n",
          "**Selection (R-44 disclosure).** 66 configurations were screened (outer seed 42, 10 trials, L0) and the "
          "best 5 kept (R-50 re-screen for ET and RF). The seed-42 screening folds are the seed-42 outer folds used "
          "here, so the finalists were chosen on part of the data they are scored on. ET-level-F1 was put into L1 "
          "because it ranked 1st in the screen (R-51 step 1); xgb-level-F1 because it ranked 2nd in the L0 finals "
          "reported below (R-51 step 3). Both choices are slightly optimistic for the finalists, as was the paper's "
          "choice of XGBoost.\n",
          f"**Reproduction check:** the Phase 4 reproduction equals the Phase 1 numbers (max |difference| over "
          "units and metrics: " + ", ".join(f"{r['level']} {max(r['max_abs_diff_' + m] for m in METRICS4):.2e}"
                                            for _, r in chk.iterrows()) + ").\n",
          "## Sectors won (better than the reproduction in all 5 seeds), per metric\n",
          "Count of sectors (0–5); per-sector decisions, no averaging over sectors.\n", df_to_markdown(wp), ""]
    for level, title in (("L0", "L0: the paper's CV"), ("L1", "L1: purged CV (robustness, R-46 as amended by R-49 and R-51: ET-level-F1, the L0-final top 2 and the reproduction; persistence computed on the recorded folds, R-53)")):
        if level not in levels:
            continue
        md += [f"## {title}\n", "Per sector; mean ± std over the 5 seed-level CV means; no averaging over sectors.\n",
               df_to_markdown(tab[tab["level"] == level].drop(columns="level").dropna(axis=1, how="all")), ""]
    md += ["## Paired MAE difference, model − reproduction, per seed (% VWC; negative = model better)\n",
           "Same outer folds for every model (paired). Sector `mean` = **unweighted mean over the 5 sectors**. "
           "`min Δ`, `max Δ` = range over 5 seeds. All metrics: `phase4_trackR_paired.csv`.\n", df_to_markdown(pw.round(3)), ""]
    if len(rob):
        md += ["## L1 robustness (R-46): does the L0 advantage survive purged CV?\n",
               "Δ = finalist MAE − reproduction MAE, mean over the 5 seeds (negative = finalist better). Sector "
               "`mean` = **unweighted mean over the 5 sectors**. `retained` = Δ L1 / Δ L0.\n", df_to_markdown(rob.round(3)), ""]
    md += ["## Each model against persistence, on the published target (R-53, R-59)\n",
           "Per sector, MAE mean over the 5 seeds; Δ = model − persistence, paired per seed (range over 5 seeds); "
           "skill = 1 − MAE / MAE_persistence (R-13). No averaging over sectors. All of this is **on the published "
           "target (the mean of rows i to i+143 of the file, often spanning far more than 24 h)**, where persistence is a weak floor; on Track M's "
           "true 24-h target no model beat persistence (R-37).\n", df_to_markdown(vp.round(3)), ""]
    sm = ph_sum.round(3)
    _g = ph_sum.set_index("group")
    n_all_win = int(_g.loc["all screened", "better in all 5 sectors (seed 42)"])
    n_f1_win = int(_g.loc["F1", "better in all 5 sectors (seed 42)"])
    med_all = float(_g.loc["all screened", "median mean Δ"])
    md += ["## Screening, post hoc, descriptive; does not change the verdict (R-54, R-58): screen ran seed 42 only\n",
           "**What exists.** The screen ran **outer seed 42 only** (D-41, R-44), so a mean and range over 5 seeds "
           "do not exist for the screened candidates and cannot be made without re-running (not allowed). Instead: "
           "per candidate, the seed-42 L0 MAE difference against the reproduction in each sector, its **unweighted "
           "mean over the 5 sectors** and its range over the sectors; \"better in all 5 sectors\" replaces \"in all "
           "5 seeds\". ET and RF use their R-50 re-screen. The second table checks selection optimism on the 5 "
           "finalists with the 5-seed finals: seed 42 = the folds the screen chose on; seeds 43–46 = folds not used "
           "for choosing (same rows, different fold assignment); it is the selection-effect evidence (R-58).\n",
           f"**Finding (R-58).** The advantage over the reproduction comes from the F1 past-data features ({n_f1_win} of "
           f"the {n_all_win} candidates that win in all 5 sectors use F1), not from tree ensembles in general (the "
           f"median screened candidate is {'worse' if med_all > 0 else 'better'} than the reproduction, "
           f"{med_all:+.3f} % VWC).\n",
           df_to_markdown(sm), "", df_to_markdown(ph_sel.round(3)), "",
           df_to_markdown(ph_tab.round(3)), ""]
    md += ["## R-51 chain run summary\n", df_to_markdown(runs.round(2)), ""]
    r0, r1 = (rec[(rec["level"] == lv) & (rec["model"] == "Adamo reproduction")].iloc[0] for lv in ("L0", "L1"))
    md += ["---\n",
           "¹ **Reconciliation with Checkpoint 1 (R-55).** The reproduction's MAE goes 2.182 → 3.465 (L0 → L1) "
           "in these tables and 1.52 → 2.15 in the Checkpoint 1 ladder. The two use different aggregations. Here "
           "it is the unweighted mean over the 5 sectors of the per-sector CV means. The ladder pooled the "
           "out-of-fold predictions of all rows of all sectors (row-weighted). Sector S3 has the largest error "
           f"(L0 {r0['MAE S3']:.3f}, L1 {r1['MAE S3']:.3f}) but only {int(r0['rows S3'])} of "
           f"{int(sum(r0[f'rows S{s}'] for s in cfg['sectors']))} rows, so it counts for 1/5 in the unweighted mean "
           "and much less when weighted by rows. Recomputed from the Phase 4 prediction files, the pooled values "
           f"are {r0['pooled out-of-fold, all rows (computed here)']:.3f} (L0) and "
           f"{r1['pooled out-of-fold, all rows (computed here)']:.3f} (L1), against the ladder's "
           f"{r0['pooled, Phase 1 ladder (Checkpoint 1)']:.3f} and {r1['pooled, Phase 1 ladder (Checkpoint 1)']:.3f}; "
           f"the row-weighted mean of the per-sector MAEs is {r0['row-weighted mean of the per-sector MAEs']:.3f} "
           f"and {r1['row-weighted mean of the per-sector MAEs']:.3f}. Same predictions, same folds; only the "
           "weighting differs. [phase4_pooled_reconciliation]\n",
           df_to_markdown(rec.round(3)), ""]
    (T / "phase4_trackR.md").write_text("\n".join(md), encoding="utf-8")
    figure(cfg, levels)
    # plain ASCII console message: the markdown holds non-ASCII symbols that a cp1252 console cannot print
    print(f"written: {T / 'phase4_trackR.md'} (+ .csv, _wins, _paired, _paired_MAE_wide, _L1_robustness), "
          f"{T / 'phase4_4b_runs.csv'}, figure phase4_trackR_mae.png/.pdf; levels {levels}")
