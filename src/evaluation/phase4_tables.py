"""Phase 4 tables and figure from the cached nested-CV units (R-45, R-46; DECISIONS D-41 ... D-43).

Outputs:
    reports/tables/phase4_screen.{csv,md}     every screened configuration (seed 42, 10 trials) + references
    reports/tables/phase4_trackR.{csv,md}     L0 and L1: paper Table 3 · reproduction · finalists (mean ± std),
                                              paired "better" (all 5 seeds), sectors won per metric
    reports/tables/phase4_repro_check.csv     Phase 4 reproduction vs the Phase 1 L0 numbers (must be equal)
    reports/figures/phase4_trackR_mae.{png,pdf}

Usage:
    python -m src.models.phase4 --config configs/phase4.yaml --stage tables
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.models.phase4 import HIGHER_BETTER, METRICS4, PERSIST, REPRO, finalists, read_tasks, unit_rows


def load_level(cfg: dict, level: str) -> pd.DataFrame:
    """Seed-level CV means of every complete (configuration, sector, seed) of a level (from tasks.jsonl)."""
    return unit_rows(cfg, level)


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
    r = load_level(cfg, "screen")
    r["configuration"] = [name(a, t, f) for a, t, f in zip(r["algo"], r["target"], r["fs"])]
    w = r.pivot_table(index="configuration", columns="sector", values="MAE")
    rep = w.loc["Adamo reproduction"]
    d = w.sub(rep, axis=1)
    w.columns = [f"MAE_S{c}" for c in w.columns]
    d.columns = [f"minus_repro_S{c}" for c in d.columns]
    w = w.join(d)
    w["sectors_below_repro"] = (d < 0).sum(axis=1)
    agg = r.groupby("configuration").agg(mean_sector_MAE=("MAE", "mean"), mean_R2=("R2", "mean"),
                                         mean_F1_macro=("F1_macro", "mean"), mean_Accuracy=("Accuracy", "mean"),
                                         trials_run_mean=("n_trials_mean", "mean"), cpu_min=("time_s", "sum"))
    agg["cpu_min"] = agg["cpu_min"] / 60
    t = agg.join(w).sort_values("mean_sector_MAE").reset_index()
    fin = {name(*f) for f in finalists(cfg)}
    t.insert(0, "rank", np.arange(1, len(t) + 1))
    t["finalist"] = t["configuration"].isin(fin)
    return t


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
        for m in METRICS4:
            rec = {"level": level, "sector": s, "metric": m,
                   "paper Table 3 (p. 11), indicative": cfg["paper_table3"][s][m] if level == "L0" else np.nan,
                   "Adamo reproduction": ms(rep.loc[s][m])}
            for f in fins:
                g = r[(r["algo"] == f[0]) & (r["target"] == f[1]) & (r["fs"] == f[2]) & (r["sector"] == s)].set_index("seed")
                nm = name(*f)
                diff = (g[m] - rep.loc[s][m].reindex(g.index))
                better = (diff > 0).all() if HIGHER_BETTER[m] else (diff < 0).all()
                rec[nm] = ms(g[m])
                rec[f"{nm}: vs reproduction"] = ("better" if better else "not better") + f" ({int((diff > 0).sum() if HIGHER_BETTER[m] else (diff < 0).sum())}/{len(diff)} seeds)"
            rows.append(rec)
    t = pd.DataFrame(rows)
    for f in fins:
        nm = name(*f)
        for m in METRICS4:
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
        ax.set_title({"L0": "L0: paper's CV (Track R)", "L1": "L1: purged CV, top 2 + reproduction (Track R)"}[level])
        ax.set_xlabel("Sector")
        ax.legend(fontsize=7, loc="upper left")
    axes[0].set_ylabel("MAE (% VWC), mean ± std over 5 seeds")
    save(fig, cfg["paths"]["figures_dir"] / "phase4_trackR_mae", dpi=cfg["figure_dpi"], pdf=True)


def write_tables(cfg: dict) -> None:
    T = cfg["paths"]["tables_dir"]
    sc = screen_table(cfg)
    tw, capped = trials_tables(cfg, "screen", cfg["phase4"]["screen_trials"])
    sc = sc.merge(tw, on="configuration", how="left")
    sc.to_csv(T / "phase4_screen.csv", index=False)
    capped.to_csv(T / "phase4_screen_capped.csv", index=False)
    (T / "phase4_screen.md").write_text(
        "# Phase 4 screening (Track R, L0, nested CV, outer seed 42, 10 inner trials; D-41)\n\n"
        "Every screened configuration, ranked by the unweighted mean over sectors of the seed-42 CV-mean MAE "
        "(% VWC). The top 5 go to the finals. References (no tuning): Adamo reproduction, persistence. "
        "`minus_repro_Sk` = configuration MAE − reproduction MAE in sector k (negative = better). "
        "`trials_Sk` = inner trials completed over the 5 outer folds / designed (10 per fold; `linear` 1), "
        f"with the number of folds stopped at the {cfg['phase4']['screen_timeout_s']} s cap.\n\n"
        + df_to_markdown(sc.round(3)) + "\n\n"
        f"## Tasks stopped at the time cap before their designed trials ({len(capped)})\n\n"
        + (df_to_markdown(capped.round(1)) if len(capped) else "None.") + "\n", encoding="utf-8")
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
    wp = win.pivot_table(index=["level", "configuration"], columns="metric", values="sectors_better_all_5_seeds").reset_index()
    md = ["# Phase 4: candidates vs the Adamo reproduction under the paper's protocol (Track R; R-42 ... R-47)\n",
          "Mean ± std over 5 seeds of the seed-level CV mean (mean of 5 outer-fold scores, R-22). Nested CV: "
          "hyperparameters tuned inside each outer training fold (3 inner grouped folds, 30 trials). *vs reproduction*: "
          "**better** only if the finalist beats the reproduction in all 5 seeds on the same outer folds (paired). "
          "The paper column is **indicative**: protocol details the paper does not state differ (R-22); the data are byte-identical to the public record (R-48). "
          "Persistence is a reference row.\n",
          "**Caveats (R-47).** The paper's protocol has the issues found in Phase 1: a row-window target that can "
          "span far more than 24 h, a CV whose test windows leak into training (L0 → L1), and R² that mostly "
          "measures the season/plateau contrast. The Track M verdict (R-37, tag `v1.0-adamo-comparison`) remains "
          "the more reliable test. The finalists were picked as the best 5 of 66 on the same folds (screening), "
          "which is slightly optimistic, as was the paper's choice of XGBoost.\n",
          f"**Reproduction check:** the Phase 4 reproduction equals the Phase 1 numbers (max |difference| over "
          "units and metrics: " + ", ".join(f"{r['level']} {max(r['max_abs_diff_' + m] for m in METRICS4):.2e}"
                                            for _, r in chk.iterrows()) + ").\n",
          "## Sectors won (better in all 5 seeds), per metric\n", df_to_markdown(wp), ""]
    for level, title in (("L0", "L0: the paper's CV"), ("L1", "L1: purged CV (robustness, R-46 as amended by R-49: top 2 finalists + reproduction)")):
        if level not in levels:
            continue
        md += [f"## {title}\n", df_to_markdown(tab[tab["level"] == level].drop(columns="level")
                                                .dropna(axis=1, how="all")), ""]
    (T / "phase4_trackR.md").write_text("\n".join(md), encoding="utf-8")
    figure(cfg, levels)
    print("\n".join(md[:6]))
