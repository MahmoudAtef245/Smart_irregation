"""P-09: tables, labelled refits and figures for the supervisor comparison (A) and the methods document (B).

Every metric comes from the recorded Phase 4 L0 task records (tag v1.1-trackR); nothing is trained or tuned.
Refits (D-51) use recorded hyperparameters only and are labelled in every output:
    sensitivity  out-of-fold refit of the seed-42 fold models (must reproduce the recorded fold predictions)
    shap         one refit per sector on all rows (ET: recorded set of seed 42, outer fold 0; reproduction: A-05)

Outputs:
    reports/tables/p9_comparison.{csv,md}        A: Table 3 metrics + RMSE, published | reproduction | ET
    reports/tables/p9_et_l0.{csv,md}             B: ET-level-F1 per sector (+ persistence reference)
    reports/tables/p9_summary.csv                A: counts of cells where ET beats the published value / reproduction
    reports/tables/p9_class_shares.csv           Fig. 5 analogue numbers
    reports/tables/p9_sensitivity_boxstats.csv   Fig. 6 analogue numbers (refit, labelled)
    reports/tables/p9_refit_identity.csv         refit vs recorded fold predictions
    reports/tables/p9_shap_global.csv, p9_et_mdi.csv, p9_shap_additivity.csv   Fig. 7 analogue (refit, labelled)
    data/processed/p9_shap_{et,repro}.csv        SHAP values and inputs of the sampled rows (refit, labelled)
    reports/paper/figures/*, reports/supervisor/figures/*   PNG (300 dpi) + PDF

Usage:
    python -m src.evaluation.p09_reports --config configs/p09_reports.yaml --stage all
    (stages: tables, refit = sensitivity + shap, figures, docs, all)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase4_tables import load_level
from src.features.trackm import agronomic_class
from src.models.adamo import make_adamo
from src.models.phase4 import PERSIST, REPRO, make_candidate, outer_folds, read_tasks, track_r_data
from src.utils import PROJECT_ROOT, load_config, set_seeds

W = "water_vol_to_24h"
HIGHER = {"MAE": False, "RMSE": False, "R2": True, "F1_macro": True, "Accuracy": True}
LABEL = {"F1_macro": "F1-macro", "Accuracy": "Accuracy", "MAE": "MAE (% VWC)", "R2": "R²", "RMSE": "RMSE (% VWC)"}
REFIT_NOTE = "refit with recorded hyperparameters (P-09, D-51)"


# --------------------------------------------------------------------------------------------- helpers
def pdir(cfg: dict, key: str) -> Path:
    return PROJECT_ROOT / cfg["p09"][key]


def interim(cfg: dict) -> Path:
    d = cfg["paths"]["interim_dir"] / cfg["p09"]["interim_subdir"]
    d.mkdir(parents=True, exist_ok=True)
    return d


def et_key(cfg: dict) -> tuple[str, str, str]:
    a, t, f = cfg["p09"]["model"]
    return a, t, f


def ms(v: pd.Series) -> str:
    return f"{v.mean():.3f} ± {v.std(ddof=1):.3f}"


def et_params(cfg: dict, rec: dict) -> dict:
    return {k: (int(v) if k in cfg["p09"]["int_params"] else v) for k, v in rec["params"].items()}


def et_tasks(cfg: dict) -> pd.DataFrame:
    a, t, f = et_key(cfg)
    r = read_tasks(cfg, cfg["p09"]["level"])
    return r[(r["algo"] == a) & (r["target"] == t) & (r["fs"] == f)]


def recorded_pred(cfg: dict, algo: str, target: str, fs: str, s: int, seed: int, fold: int) -> dict:
    key = f"{algo}__{target}__{fs}__s{s}__seed{seed}__fold{fold}"
    z = np.load(cfg["paths"]["interim_dir"] / "phase4" / cfg["p09"]["level"] / "pred" / f"{key}.npz")
    return {"te": z["te"], "p": z["p"]}


# --------------------------------------------------------------------------------------------- tables
def comparison(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """A: per sector x metric, published | reproduction | ET, differences and marks (D-51 (1))."""
    a, t, f = et_key(cfg)
    u = load_level(cfg, cfg["p09"]["level"])
    et = u[(u["algo"] == a) & (u["target"] == t) & (u["fs"] == f)].set_index(["sector", "seed"])
    rp = u[u["algo"] == REPRO].set_index(["sector", "seed"])
    pe = u[u["algo"] == PERSIST].set_index(["sector", "seed"])
    prec = cfg["p09"]["paper_precision"]
    ref = pd.read_csv(cfg["paths"]["tables_dir"] / "phase4_trackR.csv")
    ref = ref[ref["level"] == cfg["p09"]["level"]].set_index(["sector", "metric"])
    rows, brows = [], []
    for s in cfg["sectors"]:
        for m in cfg["p09"]["metrics"]:
            e, r = et.loc[s][m], rp.loc[s][m]
            pub = cfg["paper_table3"][s].get(m)
            d = (e - r)
            sign = -1 if not HIGHER[m] else 1
            k = int((sign * d > 0).sum())
            row = {"sector": s, "metric": m,
                   "published (Table 3, p. 11)": "not stated in the paper" if pub is None else pub,
                   "our reproduction": ms(r), "ET-level-F1": ms(e)}
            if pub is None:
                row |= {"ET − published": "—", "ET − published (%)": "—", "ET beats published": "n/a",
                        "reproduction − published (%)": "—"}
            else:
                beats = (e.mean() < pub) if not HIGHER[m] else (e.mean() > pub)
                equal = round(e.mean(), prec) == round(pub, prec)
                row |= {"ET − published": f"{e.mean() - pub:+.3f}",
                        "ET − published (%)": f"{100 * (e.mean() - pub) / pub:+.1f}",
                        "ET beats published": ("yes" if beats else "NO") + (" (equal at the paper's precision)" if equal else ""),
                        "reproduction − published (%)": f"{100 * (r.mean() - pub) / pub:+.1f}"}
            row |= {"ET − reproduction (mean of 5 paired seeds)": f"{d.mean():+.3f}",
                    "ET better than reproduction": f"{'yes' if k == 5 else 'NO'} ({k}/5 seeds)"}
            # D-51 (1): the strings must equal the committed Phase 4 table
            rr = ref.loc[(s, m)]
            assert rr["Adamo reproduction"] == row["our reproduction"], (s, m)
            assert rr["et | level | F1"] == row["ET-level-F1"], (s, m)
            assert rr["et | level | F1: vs reproduction"].endswith(f"({k}/5 seeds)"), (s, m)
            rows.append(row)
            brows.append({"sector": s, "metric": m, "ET-level-F1 (mean ± std, 5 seeds)": ms(e),
                          "ET range over 5 seeds": f"{e.min():.3f} to {e.max():.3f}",
                          "persistence (reference, no training)": ms(pe.loc[s][m])})
    comp = pd.DataFrame(rows)
    ett = pd.DataFrame(brows)
    ett["sector"] = ett["sector"].astype(object)
    # unweighted mean over the 5 sectors for B (R-55 convention)
    for m in cfg["p09"]["metrics"]:
        seedmean = et.reset_index().groupby("seed")[m].mean()
        ett.loc[len(ett)] = {"sector": "mean (unweighted over sectors)", "metric": m,
                             "ET-level-F1 (mean ± std, 5 seeds)": ms(seedmean),
                             "ET range over 5 seeds": f"{seedmean.min():.3f} to {seedmean.max():.3f}",
                             "persistence (reference, no training)": ms(pe.reset_index().groupby("seed")[m].mean())}
    t3 = comp[comp["ET beats published"] != "n/a"]
    summ = pd.DataFrame([
        {"comparison": "ET mean beats the published Table 3 value", "cells": len(t3),
         "count": int(t3["ET beats published"].str.startswith("yes").sum())},
        {"comparison": "… of which equal at the paper's 2-decimal precision", "cells": len(t3),
         "count": int(t3["ET beats published"].str.contains("equal").sum())},
        {"comparison": "ET better than the reproduction in all 5 seeds (Table 3 metrics)", "cells": len(t3),
         "count": int(t3["ET better than reproduction"].str.startswith("yes").sum())},
        {"comparison": "ET better than the reproduction in all 5 seeds (incl. RMSE)", "cells": len(comp),
         "count": int(comp["ET better than reproduction"].str.startswith("yes").sum())},
    ] + [{"comparison": f"ET mean beats the published value: {m}", "cells": 5,
          "count": int(t3[t3["metric"] == m]["ET beats published"].str.startswith("yes").sum())}
         for m in ["F1_macro", "Accuracy", "MAE", "R2"]]
      + [{"comparison": f"Table 3 metrics in which ET's mean beats the published value: sector {s}", "cells": 4,
          "count": int(t3[t3["sector"] == s]["ET beats published"].str.startswith("yes").sum())}
         for s in cfg["sectors"]])
    return comp, ett, summ


def class_shares(cfg: dict) -> pd.DataFrame:
    """Fig. 5 analogue: class shares of the target (all rows) and of the recorded out-of-fold predictions."""
    a, t, f = et_key(cfg)
    names = cfg["class_names"]
    out = []
    for s in cfg["sectors"]:
        d = track_r_data(cfg, s, "F0")
        th = cfg["thresholds"][s]
        series = {"target": agronomic_class(d["y"], th)}
        for lab, (al, tg, fs) in {"reproduction (out-of-fold)": (REPRO, "level", "F0"),
                                  "ET-level-F1 (out-of-fold)": (a, t, f)}.items():
            cls = []
            for seed in cfg["seeds"]:
                for k in range(cfg["cv"]["n_splits"]):
                    cls.append(agronomic_class(recorded_pred(cfg, al, tg, fs, s, seed, k)["p"], th))
            series[lab] = np.concatenate(cls)
        for lab, c in series.items():
            c = c[c >= 0]
            for i, n in enumerate(names):
                out.append({"sector": s, "series": lab, "class": n, "share_pct": 100 * float(np.mean(c == i)),
                            "n": int(len(c))})
    return pd.DataFrame(out)


def write_tables(cfg: dict) -> None:
    td = cfg["paths"]["tables_dir"]
    comp, ett, summ = comparison(cfg)
    comp.to_csv(td / "p9_comparison.csv", index=False)
    ett.to_csv(td / "p9_et_l0.csv", index=False)
    summ.to_csv(td / "p9_summary.csv", index=False)
    (td / "p9_comparison.md").write_text(
        "# P-09 (A): Table 3 metrics + RMSE, L0 (published files, published target, the paper's 3-day group CV)\n\n"
        "Source: `data/interim/phase4/L0/tasks.jsonl` (tag v1.1-trackR); strings checked equal to `phase4_trackR.csv`. "
        "± = std over the 5 seed-level CV means. **NO** = ET does not beat that value.\n\n"
        + df_to_markdown(comp) + "\n\n" + df_to_markdown(summ) + "\n", encoding="utf-8")
    (td / "p9_et_l0.md").write_text(
        "# P-09 (B): ET-level-F1, L0, per sector\n\n" + df_to_markdown(ett) + "\n", encoding="utf-8")
    class_shares(cfg).to_csv(td / "p9_class_shares.csv", index=False)
    hyperparams(cfg).to_csv(td / "p9_et_hyperparams_l0.csv", index=False)
    print("tables written", flush=True)


def hyperparams(cfg: dict) -> pd.DataFrame:
    """B: the ET values chosen by the inner CV in the 25 outer folds (5 seeds x 5 folds) of each sector."""
    tk = et_tasks(cfg)
    p = pd.json_normalize(tk["params"].tolist())
    p["sector"] = tk["sector"].to_numpy()
    out = []
    for s, g in p.groupby("sector"):
        row = {"sector": s, "outer folds": len(g),
               "trials per fold (min-max)": f"{tk[tk['sector'] == s]['n_trials'].min()}-{tk[tk['sector'] == s]['n_trials'].max()}"}
        for c in ["n_estimators", "max_depth", "min_samples_leaf", "max_features"]:
            v = g[c]
            fmt = (lambda x: f"{x:.2f}") if c == "max_features" else (lambda x: f"{int(x)}")
            row[c] = f"{fmt(v.median())} [{fmt(v.min())}, {fmt(v.max())}]"
        out.append(row)
    return pd.DataFrame(out)


# --------------------------------------------------------------------------------------------- refits
def sensitivity(cfg: dict) -> None:
    """D-51 (3): out-of-fold refit of the seed-42 fold models; identity check; water scenarios."""
    a, t, f = et_key(cfg)
    q = cfg["p09"]
    seed = q["sens_seed"]
    tk = et_tasks(cfg)
    deltas, ident = [], []
    for s in cfg["sectors"]:
        for lab, fs in (("reproduction", "F0"), ("ET-level-F1", f)):
            d = track_r_data(cfg, s, fs)
            for k, (tr, te) in enumerate(outer_folds(cfg, d, seed, purge=False)):
                set_seeds(seed)
                if lab == "reproduction":
                    rec = recorded_pred(cfg, REPRO, "level", "F0", s, seed, k)
                    mdl = make_adamo(cfg, d["feats"], seed).fit(d["Xraw"].iloc[tr], d["y"][tr])
                    pred = lambda Xr, Xf: mdl.predict(Xr)  # noqa: E731
                else:
                    rec = recorded_pred(cfg, a, t, f, s, seed, k)
                    r = tk[(tk["sector"] == s) & (tk["seed"] == seed) & (tk["fold"] == k)].iloc[0]
                    c = make_candidate(cfg, a, t, et_params(cfg, r), d["feats"], seed, s)
                    c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])
                    pred = c.predict
                assert np.array_equal(rec["te"], te), (s, lab, k)
                Xr, Xf = d["Xraw"].iloc[te].copy(), d["Xff"].iloc[te].copy()
                p0 = np.asarray(pred(Xr, Xf), float)
                ident.append({"sector": s, "model": lab, "seed": seed, "fold": k, "rows": len(te),
                              "max_abs_diff_vs_recorded": float(np.max(np.abs(p0 - rec["p"])))})
                for mins in q["sens_minutes"]:
                    Xr2, Xf2 = Xr.copy(), Xf.copy()
                    add = mins * q["sens_flow_rate"]
                    Xr2[W] = Xr2[W] + add
                    Xf2[W] = Xf2[W] + add
                    dv = np.asarray(pred(Xr2, Xf2), float) - p0
                    deltas.append(pd.DataFrame({"sector": s, "model": lab, "fold": k, "minutes": mins,
                                                "row": te, "delta_vwc": dv}))
            print(f"sensitivity S{s} {lab} done", flush=True)
    dd = pd.concat(deltas, ignore_index=True)
    dd.to_csv(interim(cfg) / "p9_sensitivity_deltas.csv.gz", index=False)
    stats = []
    for (s, lab, mins), g in dd.groupby(["sector", "model", "minutes"]):
        v = g["delta_vwc"].to_numpy()
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        iqr = q3 - q1
        lo, hi = v[v >= q1 - 1.5 * iqr].min(), v[v <= q3 + 1.5 * iqr].max()
        stats.append({"sector": s, "model": lab, "minutes": mins, "added_litres": mins * q["sens_flow_rate"],
                      "n": len(v), "mean": v.mean(), "q1": q1, "median": med, "q3": q3, "whislo": lo, "whishi": hi,
                      "min": v.min(), "max": v.max(), "share_negative_pct": 100 * float(np.mean(v < 0)),
                      "share_zero_pct": 100 * float(np.mean(v == 0)), "label": REFIT_NOTE + ", out-of-fold, seed 42"})
    td = cfg["paths"]["tables_dir"]
    pd.DataFrame(stats).to_csv(td / "p9_sensitivity_boxstats.csv", index=False)
    pd.DataFrame(ident).to_csv(td / "p9_refit_identity.csv", index=False)


def shap_refit(cfg: dict) -> None:
    """D-51 (4): one refit per sector on all rows; TreeSHAP on a seeded sample; ET impurity importance."""
    import shap
    a, t, f = et_key(cfg)
    q = cfg["p09"]
    tk = et_tasks(cfg)
    glob, mdi, add = [], [], []
    for lab, fs in (("reproduction", "F0"), ("ET-level-F1", f)):
        vals = []
        for s in cfg["sectors"]:
            d = track_r_data(cfg, s, fs)
            n = len(d["y"])
            rng = np.random.default_rng(q["shap_seed"])
            idx = np.sort(rng.choice(n, size=min(q["shap_rows"], n), replace=False))
            set_seeds(q["refit_seed"])
            if lab == "reproduction":
                mdl = make_adamo(cfg, d["feats"], q["refit_seed"]).fit(d["Xraw"], d["y"])
                params = "A-05 (xgboost defaults + monotone water)"
            else:
                r = tk[(tk["sector"] == s) & (tk["seed"] == q["refit_seed"]) & (tk["fold"] == q["refit_fold"])].iloc[0]
                c = make_candidate(cfg, a, t, et_params(cfg, r), d["feats"], q["refit_seed"], s)
                c.fit(d["Xraw"], d["Xff"], d["y"])
                mdl = c.model
                params = json.dumps(et_params(cfg, r))
                for feat, imp in zip(d["feats"], mdl.feature_importances_):
                    mdi.append({"sector": s, "feature": feat, "mdi": float(imp), "params": params, "label": REFIT_NOTE})
            X = d["Xraw"][d["feats"]].iloc[idx]
            ex = shap.TreeExplainer(mdl)
            sv = np.asarray(ex.shap_values(X, check_additivity=False))
            base = float(np.ravel(ex.expected_value)[0])
            pr = np.asarray(mdl.predict(X), float)
            add.append({"model": lab, "sector": s, "rows": len(idx), "params": params,
                        "max_abs_additivity_error": float(np.max(np.abs(sv.sum(1) + base - pr)))})
            w = pd.DataFrame(sv, columns=[f"shap__{c_}" for c_ in d["feats"]])
            w = pd.concat([w, X.reset_index(drop=True).add_prefix("x__")], axis=1)
            w.insert(0, "row", idx)
            w.insert(0, "sector", s)
            vals.append(w)
            for j, feat in enumerate(d["feats"]):
                glob.append({"model": lab, "sector": s, "feature": feat, "mean_abs_shap": float(np.mean(np.abs(sv[:, j])))})
            print(f"shap {lab} S{s}: {len(idx)} rows", flush=True)
        out = pd.concat(vals, ignore_index=True)
        out["label"] = REFIT_NOTE + ", one refit per sector on all rows"
        out.to_csv(cfg["paths"]["processed_dir"] / f"p9_shap_{'et' if lab != 'reproduction' else 'repro'}.csv",
                   index=False, float_format="%.6g")
    g = pd.DataFrame(glob)
    gm = (g.groupby(["model", "feature"])["mean_abs_shap"].mean().rename("mean_abs_shap_unweighted_over_sectors")
          .reset_index().sort_values(["model", "mean_abs_shap_unweighted_over_sectors"], ascending=[True, False]))
    td = cfg["paths"]["tables_dir"]
    g.to_csv(td / "p9_shap_by_sector.csv", index=False)
    gm.assign(label=REFIT_NOTE).to_csv(td / "p9_shap_global.csv", index=False)
    pd.DataFrame(mdi).to_csv(td / "p9_et_mdi.csv", index=False)
    pd.DataFrame(add).to_csv(td / "p9_shap_additivity.csv", index=False)


# --------------------------------------------------------------------------------------------- figures
def _save(cfg: dict, fig, key: str, name: str) -> None:
    from src.viz.style import save
    save(fig, pdir(cfg, key) / "figures" / name, dpi=cfg["figure_dpi"], pdf=True)


def fig_dataset(cfg: dict) -> None:
    """Fig. 4 analogue (data, no model): published soil moisture per sector."""
    import matplotlib.pyplot as plt
    from src.viz.style import SECTOR_COLORS
    fig, axes = plt.subplots(len(cfg["sectors"]), 1, figsize=(9, 9), sharex=True)
    for ax, s in zip(axes, cfg["sectors"]):
        d = track_r_data(cfg, s, "F0")["df"]
        ax.scatter(d["ts"], d["soil_moisture"], s=0.6, color=SECTOR_COLORS[s], rasterized=True)
        ax.set_ylim(0, 100)
        ax.set_ylabel("% VWC")
        ax.set_title(f"Sector {s}: {len(d):,} rows in the published preprocessed file", fontsize=9, loc="left")
    axes[-1].set_xlabel("Date (2025)")
    fig.suptitle("Soil moisture in the published preprocessed files (retained rows only)", fontsize=11)
    _save(cfg, fig, "paper_dir", "fig4_dataset_soil_moisture")


def _pies(cfg: dict, series: list[str], key: str, name: str, title: str) -> None:
    import matplotlib.pyplot as plt
    from src.viz.style import CLASS_COLORS
    cs = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_class_shares.csv")
    names = cfg["class_names"]
    fig, axes = plt.subplots(len(series), len(cfg["sectors"]), figsize=(3.0 * len(cfg["sectors"]), 3.1 * len(series)),
                             squeeze=False)
    for i, ser in enumerate(series):
        for j, s in enumerate(cfg["sectors"]):
            ax = axes[i, j]
            g = cs[(cs["sector"] == s) & (cs["series"] == ser)].set_index("class").reindex(names)
            v = g["share_pct"].to_numpy()
            keep = v > 0
            ax.pie(v[keep], colors=[CLASS_COLORS[n] for n, k_ in zip(names, keep) if k_],
                   autopct=lambda p: f"{p:.1f}%" if p >= 4 else "", pctdistance=0.72, startangle=90,
                   counterclock=False, wedgeprops={"edgecolor": "white", "linewidth": 0.8}, textprops={"fontsize": 8})
            ax.set_title(f"Sector {s}" if i == 0 else "", fontsize=10)
            if j == 0:
                ax.text(-1.55, 0, ser, rotation=90, va="center", ha="center", fontsize=9)
    handles = [plt.matplotlib.patches.Patch(color=CLASS_COLORS[n], label=n) for n in names]
    fig.legend(handles=handles, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(title, fontsize=11)
    _save(cfg, fig, key, name)


def _box(ax, st: pd.DataFrame, positions, color, width: float) -> None:
    stats = [{"med": r["median"], "q1": r["q1"], "q3": r["q3"], "whislo": r["whislo"], "whishi": r["whishi"],
              "mean": r["mean"], "label": ""} for _, r in st.iterrows()]
    ax.bxp(stats, positions=positions, widths=width, showfliers=False, showmeans=True, patch_artist=True,
           boxprops={"facecolor": color, "alpha": 0.55, "edgecolor": color},
           medianprops={"color": "black"}, whiskerprops={"color": color}, capprops={"color": color},
           meanprops={"marker": "D", "markersize": 3, "markerfacecolor": "black", "markeredgecolor": "black"})


def fig_sensitivity(cfg: dict, models: list[str], key: str, name: str, title: str) -> None:
    import matplotlib.pyplot as plt
    from src.viz.style import CATEGORICAL
    st = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_sensitivity_boxstats.csv")
    idt = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_refit_identity.csv")
    mins = cfg["p09"]["sens_minutes"]
    fig, axes = plt.subplots(1, len(cfg["sectors"]), figsize=(3.4 * len(cfg["sectors"]), 3.8), sharey=False)
    colors = {"reproduction": CATEGORICAL[1], "ET-level-F1": CATEGORICAL[0]}
    w = 0.8 / len(models)
    for ax, s in zip(axes, cfg["sectors"]):
        for i, m in enumerate(models):
            g = st[(st["sector"] == s) & (st["model"] == m)].sort_values("minutes")
            _box(ax, g, np.arange(len(mins)) + (i - (len(models) - 1) / 2) * w, colors[m], w * 0.85)
        ax.axhline(0, color="#999999", lw=0.8, zorder=0)
        ax.set_xticks(np.arange(len(mins)), [f"+{m_}" for m_ in mins])
        ax.set_xlabel("Added irrigation (min)")
        ax.set_title(f"Sector {s}", fontsize=10)
    axes[0].set_ylabel("Predicted VWC gain Δ (% VWC)")
    if len(models) > 1:
        handles = [plt.matplotlib.patches.Patch(color=colors[m], alpha=0.55, label=m) for m in models]
        fig.legend(handles=handles, loc="lower center", ncol=len(models), bbox_to_anchor=(0.5, -0.06))
    flag = idt[idt["model"].isin(models)]["max_abs_diff_vs_recorded"].max()
    note = (f"Out-of-fold (seed 42) {REFIT_NOTE}; refit reproduces the recorded predictions (max |Δ| {flag:.1e})"
            if flag <= cfg["p09"]["identity_tol"] else
            f"WARNING: refit differs from the recorded predictions by up to {flag:.3g} % VWC")
    fig.suptitle(f"{title}\n{note}. +1 min = +{cfg['p09']['sens_flow_rate']} L. Boxes: quartiles; whiskers: 1.5 IQR; "
                 "diamond = mean; outliers not drawn", fontsize=9, y=1.1)
    _save(cfg, fig, key, name)


def _global_bars(ax, gm: pd.DataFrame, model: str, color: str) -> None:
    g = gm[gm["model"] == model].sort_values("mean_abs_shap_unweighted_over_sectors")
    ax.barh(g["feature"], g["mean_abs_shap_unweighted_over_sectors"], color=color)
    ax.set_xlabel("mean |SHAP value| (% VWC), unweighted mean over 5 sectors")
    ax.tick_params(axis="y", labelsize=7.5)
    ax.grid(axis="y", visible=False)


def fig_shap_global(cfg: dict, models: list[str], key: str, name: str, title: str) -> None:
    import matplotlib.pyplot as plt
    from src.viz.style import CATEGORICAL
    gm = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_shap_global.csv")
    colors = {"reproduction": CATEGORICAL[1], "ET-level-F1": CATEGORICAL[0]}
    nfe = [int((gm["model"] == m).sum()) for m in models]
    fig, axes = plt.subplots(1, len(models), figsize=(5.8 * len(models), 0.2 * max(nfe) + 1.6), squeeze=False)
    for ax, m in zip(axes[0], models):
        _global_bars(ax, gm, m, colors[m])
        ax.set_title(m, fontsize=10)
    fig.suptitle(f"{title}\n{REFIT_NOTE}: one model per sector on all rows; TreeSHAP on "
                 f"{cfg['p09']['shap_rows']} random rows per sector (S3: 500 of 1,118)", fontsize=9)
    _save(cfg, fig, key, name)


def fig_shap_summary(cfg: dict) -> None:
    """ET SHAP summary (beeswarm-style) per sector, top features by mean |SHAP| in that sector."""
    import matplotlib.pyplot as plt
    w = pd.read_csv(cfg["paths"]["processed_dir"] / "p9_shap_et.csv")
    top = cfg["p09"]["top_features_summary"]
    fig, axes = plt.subplots(1, len(cfg["sectors"]), figsize=(4.6 * len(cfg["sectors"]), 0.32 * top + 1.8),
                             gridspec_kw={"wspace": 0.95})
    rng = np.random.default_rng(0)
    for ax, s in zip(axes, cfg["sectors"]):
        g = w[w["sector"] == s]
        feats = [c[6:] for c in g.columns if c.startswith("shap__")]
        imp = {f: np.mean(np.abs(g[f"shap__{f}"])) for f in feats}
        order = sorted(feats, key=lambda f: imp[f])[-top:]
        for i, f in enumerate(order):
            sv, xv = g[f"shap__{f}"].to_numpy(), g[f"x__{f}"].to_numpy(float)
            lo, hi = np.nanpercentile(xv, [5, 95]) if np.isfinite(xv).any() else (0, 1)
            col = np.clip((xv - lo) / (hi - lo if hi > lo else 1), 0, 1)
            nan = ~np.isfinite(xv)
            y = i + rng.uniform(-0.3, 0.3, len(sv))
            ax.scatter(sv[~nan], y[~nan], c=col[~nan], cmap="coolwarm", s=3, alpha=0.6, rasterized=True, vmin=0, vmax=1)
            ax.scatter(sv[nan], y[nan], color="#999999", s=3, alpha=0.6, rasterized=True)
        ax.set_yticks(range(len(order)), order, fontsize=7)
        ax.axvline(0, color="#999999", lw=0.8)
        ax.set_xlabel("SHAP value (% VWC)")
        ax.set_title(f"Sector {s}", fontsize=10)
        ax.grid(axis="y", visible=False)
    sm = plt.cm.ScalarMappable(cmap="coolwarm")
    cb = fig.colorbar(sm, ax=axes, fraction=0.012, pad=0.01)
    cb.set_label("feature value (low → high, 5th–95th pct; grey = missing)", fontsize=8)
    fig.suptitle(f"ET-level-F1: SHAP summary per sector (top {top} features)\n{REFIT_NOTE}: one model per sector "
                 "on all rows; 500 random rows per sector", fontsize=9)
    _save(cfg, fig, "paper_dir", "figS1_et_shap_summary")


def fig_mdi(cfg: dict) -> None:
    import matplotlib.pyplot as plt
    m = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_et_mdi.csv")
    pv = m.pivot(index="feature", columns="sector", values="mdi")
    pv = pv.loc[pv.mean(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(6.4, 0.24 * len(pv) + 1.6))
    im = ax.imshow(pv.to_numpy(), aspect="auto", cmap="Blues")
    ax.set_yticks(range(len(pv)), pv.index, fontsize=7.5)
    ax.set_xticks(range(pv.shape[1]), [f"S{s}" for s in pv.columns])
    ax.set_xlabel("Sector")
    ax.grid(False)
    for i in range(pv.shape[0]):
        for j in range(pv.shape[1]):
            v = pv.iat[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6.5, color="white" if v > 0.3 else "#191919")
    cb = fig.colorbar(im, ax=ax, fraction=0.04)
    cb.set_label("impurity importance (share of total, unitless)", fontsize=8)
    ax.set_title(f"ET-level-F1: impurity (MDI) feature importance\n{REFIT_NOTE}: one model per sector on all rows",
                 fontsize=9)
    _save(cfg, fig, "paper_dir", "figS2_et_feature_importance")


def fig_pred_actual(cfg: dict) -> None:
    import matplotlib.pyplot as plt
    from src.viz.style import SECTOR_COLORS
    a, t, f = et_key(cfg)
    fig, axes = plt.subplots(1, len(cfg["sectors"]), figsize=(3.3 * len(cfg["sectors"]), 3.6))
    for ax, s in zip(axes, cfg["sectors"]):
        y = track_r_data(cfg, s, "F0")["y"]
        te, p = [], []
        for k in range(cfg["cv"]["n_splits"]):
            r = recorded_pred(cfg, a, t, f, s, 42, k)
            te.append(r["te"]); p.append(r["p"])
        te, p = np.concatenate(te), np.concatenate(p)
        ax.scatter(y[te], p, s=1.5, alpha=0.35, color=SECTOR_COLORS[s], rasterized=True)
        lo, hi = 0, 100
        ax.plot([lo, hi], [lo, hi], color="#191919", lw=0.8)
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
        ax.set_xlabel("Target (% VWC)")
        ax.set_title(f"Sector {s} (n = {len(te):,})", fontsize=10)
    axes[0].set_ylabel("Predicted (% VWC)")
    fig.suptitle("ET-level-F1: out-of-fold predictions vs target, seed 42 (recorded predictions, no refit); "
                 "line y = x", fontsize=9)
    _save(cfg, fig, "paper_dir", "figS3_et_pred_vs_target")


def fig_metric_bars(cfg: dict, with_comparison: bool, key: str, name: str) -> None:
    """Per-sector metric panels. B: ET only (mean ± std over 5 seeds). A: published (◆) | reproduction | ET."""
    import matplotlib.pyplot as plt
    from src.viz.style import CATEGORICAL
    a, t, f = et_key(cfg)
    u = load_level(cfg, cfg["p09"]["level"])
    et = u[(u["algo"] == a) & (u["target"] == t) & (u["fs"] == f)]
    rp = u[u["algo"] == REPRO]
    mets = cfg["p09"]["metrics"]
    fig, axes = plt.subplots(1, len(mets), figsize=(3.3 * len(mets), 3.6))
    x = np.arange(len(cfg["sectors"]))
    for ax, m in zip(axes, mets):
        groups = [("ET-level-F1", et, CATEGORICAL[0])]
        if with_comparison:
            groups = [("our reproduction", rp, CATEGORICAL[1])] + groups
        w = 0.8 / len(groups)
        for i, (lab, df, c) in enumerate(groups):
            g = df.groupby("sector")[m]
            ax.bar(x + (i - (len(groups) - 1) / 2) * w, g.mean().reindex(cfg["sectors"]), w * 0.9,
                   yerr=g.std(ddof=1).reindex(cfg["sectors"]), color=c, label=lab, error_kw={"elinewidth": 0.8})
        if with_comparison and m != "RMSE":
            ax.scatter(x, [cfg["paper_table3"][s][m] for s in cfg["sectors"]], marker="D", color="black", zorder=5,
                       s=18, label="published (Table 3, p. 11)")
        ax.set_xticks(x, [f"S{s}" for s in cfg["sectors"]])
        ax.set_xlabel("Sector")
        ax.set_title(LABEL[m] + (" (not in the paper)" if with_comparison and m == "RMSE" else ""), fontsize=10)
        if m in ("R2",):
            ax.set_ylim(min(0, float(np.nanmin(et.groupby("sector")[m].mean())) - 0.05), 1.0)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), bbox_to_anchor=(0.5, -0.1))
    fig.suptitle("Per sector, mean ± std over 5 seeds, the source paper's 3-day group CV (L0)", fontsize=9)
    _save(cfg, fig, key, name)


def figures(cfg: dict) -> None:
    from src.viz.style import apply_style
    apply_style()
    both = ["reproduction", "ET-level-F1"]
    # B (paper): ET only
    fig_dataset(cfg)
    _pies(cfg, ["target", "ET-level-F1 (out-of-fold)"], "paper_dir", "fig5_class_distribution",
          "Agronomic-class shares per sector: target (all rows) and ET-level-F1 out-of-fold predictions (5 seeds pooled)")
    fig_sensitivity(cfg, ["ET-level-F1"], "paper_dir", "fig6_sensitivity",
                    "ET-level-F1: predicted moisture gain for added irrigation")
    fig_shap_global(cfg, ["ET-level-F1"], "paper_dir", "fig7_shap_global",
                    "ET-level-F1: global feature importance (mean |SHAP|)")
    fig_shap_summary(cfg)
    fig_mdi(cfg)
    fig_pred_actual(cfg)
    fig_metric_bars(cfg, False, "paper_dir", "figS4_et_metrics_per_sector")
    # A (supervisor): side by side
    fig_metric_bars(cfg, True, "supervisor_dir", "A_table3_side_by_side")
    _pies(cfg, ["target", "reproduction (out-of-fold)", "ET-level-F1 (out-of-fold)"], "supervisor_dir",
          "A_fig5_side_by_side", "Fig. 5 analogue: class shares of the target and of the out-of-fold predictions "
          "(5 seeds pooled)")
    fig_sensitivity(cfg, both, "supervisor_dir", "A_fig6_side_by_side",
                    "Fig. 6 analogue: predicted moisture gain, reproduction vs ET-level-F1")
    fig_shap_global(cfg, both, "supervisor_dir", "A_fig7_side_by_side",
                    "Fig. 7 analogue: global mean |SHAP|, reproduction vs ET-level-F1")
    print("figures written", flush=True)


# --------------------------------------------------------------------------------------------- documents
def _md(df: pd.DataFrame) -> str:
    return df_to_markdown(df)


def block_comparison_by_metric(cfg: dict) -> str:
    c = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_comparison.csv", dtype=str, keep_default_na=False)
    c["sector"] = c["sector"].astype(int)
    parts = []
    for m in cfg["p09"]["metrics"]:
        g = c[c["metric"] == m]
        rows = []
        for _, r in g.iterrows():
            pub = r["published (Table 3, p. 11)"]
            mark = "" if str(r["ET beats published"]).startswith("yes") or r["ET beats published"] == "n/a" else " ✗"
            eq = " (=)" if "equal" in str(r["ET beats published"]) else ""
            rows.append({
                "Sector": int(r["sector"]),
                "Published (Table 3, p. 11)": pub,
                "Our reproduction": r["our reproduction"],
                "ET-level-F1": f"{r['ET-level-F1']}{mark}{eq}",
                "ET − published": "—" if r["ET − published"] == "—" else f"{r['ET − published']} ({r['ET − published (%)']} %)",
                "ET − reproduction": f"{r['ET − reproduction (mean of 5 paired seeds)']}, better in "
                                     f"{r['ET better than reproduction'].split('(')[1].split(' ')[0]} seeds"
                                     + ("" if r["ET better than reproduction"].startswith("yes") else " †"),
            })
        dirn = "higher is better" if HIGHER[m] else "lower is better"
        parts.append(f"**{LABEL[m]}** ({dirn})\n\n" + _md(pd.DataFrame(rows)))
    return "\n\n".join(parts)


def block_summary(cfg: dict) -> str:
    return _md(pd.read_csv(cfg["paths"]["tables_dir"] / "p9_summary.csv"))


def block_et_table(cfg: dict) -> str:
    e = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_et_l0.csv")
    w = e.pivot(index="sector", columns="metric", values="ET-level-F1 (mean ± std, 5 seeds)")
    order = [str(s) for s in cfg["sectors"]] + ["mean (unweighted over sectors)"]
    w = w.reindex(order)[cfg["p09"]["metrics"]].rename(columns=LABEL).reset_index().rename(columns={"sector": "Sector"})
    return _md(w)


def block_persistence(cfg: dict) -> str:
    e = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_et_l0.csv")
    e = e[e["metric"].isin(["MAE", "R2"])]
    w = e.pivot(index="sector", columns="metric", values="persistence (reference, no training)")
    order = [str(s) for s in cfg["sectors"]] + ["mean (unweighted over sectors)"]
    w = w.reindex(order)[["MAE", "R2"]].rename(columns=LABEL).reset_index().rename(columns={"sector": "Sector"})
    return _md(w)


def block_et_range(cfg: dict) -> str:
    e = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_et_l0.csv")
    w = e.pivot(index="sector", columns="metric", values="ET range over 5 seeds")
    order = [str(s) for s in cfg["sectors"]] + ["mean (unweighted over sectors)"]
    w = w.reindex(order)[["MAE", "R2"]].rename(columns=LABEL).reset_index().rename(columns={"sector": "Sector"})
    return _md(w)


def block_hyperparams(cfg: dict) -> str:
    return _md(pd.read_csv(cfg["paths"]["tables_dir"] / "p9_et_hyperparams_l0.csv"))


def block_dataset(cfg: dict) -> str:
    d = pd.read_csv(cfg["paths"]["tables_dir"] / "p5_dataset.csv")
    return _md(d)


def block_class_shares(cfg: dict, series: list[str]) -> str:
    cs = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_class_shares.csv")
    cs = cs[cs["series"].isin(series)]
    w = cs.pivot_table(index=["sector", "series"], columns="class", values="share_pct")[cfg["class_names"]]
    w = w.reindex(pd.MultiIndex.from_product([cfg["sectors"], series])).map(lambda v: f"{v:.1f}").reset_index()
    return _md(w.rename(columns={"level_0": "Sector", "level_1": "Series"}))


def block_sensitivity(cfg: dict, models: list[str]) -> str:
    st = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_sensitivity_boxstats.csv")
    st = st[st["model"].isin(models)]
    st["cell"] = [f"{m:+.3f} [{a:+.3f}, {b:+.3f}]; < 0: {n:.1f} %" for m, a, b, n in
                  zip(st["median"], st["q1"], st["q3"], st["share_negative_pct"])]
    w = st.pivot_table(index=["sector", "model"], columns="minutes", values="cell", aggfunc="first")
    w = w.reindex(pd.MultiIndex.from_product([cfg["sectors"], models]))
    w.columns = [f"+{c} min" for c in w.columns]
    return _md(w.reset_index().rename(columns={"level_0": "Sector", "level_1": "Model"}))


def block_shap(cfg: dict, model: str, top: int = 10) -> str:
    g = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_shap_global.csv")
    g = g[g["model"] == model].head(top)
    g = g[["feature", "mean_abs_shap_unweighted_over_sectors"]].copy()
    g.insert(0, "Rank", range(1, len(g) + 1))
    g["mean_abs_shap_unweighted_over_sectors"] = g["mean_abs_shap_unweighted_over_sectors"].map(lambda v: f"{v:.3f}")
    return _md(g.rename(columns={"mean_abs_shap_unweighted_over_sectors": "mean |SHAP| (% VWC)"}))


def block_identity(cfg: dict) -> str:
    i = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_refit_identity.csv")
    a = pd.read_csv(cfg["paths"]["tables_dir"] / "p9_shap_additivity.csv")
    r1 = i.groupby("model")["max_abs_diff_vs_recorded"].max().map(lambda v: f"{v:.1e}").rename(
        "Fig. 6 refits: max |refit − recorded prediction| (% VWC), 25 fold models")
    r2 = a.groupby("model")["max_abs_additivity_error"].max().map(lambda v: f"{v:.1e}").rename(
        "Fig. 7 refits: max |Σ SHAP + base − prediction| (% VWC)")
    return _md(pd.concat([r1, r2], axis=1).reset_index().rename(columns={"index": "Model", "model": "Model"}))


BLOCKS = {
    "comparison_by_metric": block_comparison_by_metric,
    "summary": block_summary,
    "et_table": block_et_table,
    "et_range": block_et_range,
    "persistence": block_persistence,
    "hyperparams": block_hyperparams,
    "dataset": block_dataset,
    "class_shares_both": lambda c: block_class_shares(c, ["target", "reproduction (out-of-fold)", "ET-level-F1 (out-of-fold)"]),
    "class_shares_et": lambda c: block_class_shares(c, ["target", "ET-level-F1 (out-of-fold)"]),
    "sensitivity_both": lambda c: block_sensitivity(c, ["reproduction", "ET-level-F1"]),
    "sensitivity_et": lambda c: block_sensitivity(c, ["ET-level-F1"]),
    "shap_et": lambda c: block_shap(c, "ET-level-F1"),
    "shap_repro": lambda c: block_shap(c, "reproduction"),
    "identity": block_identity,
}


def fill_docs(cfg: dict) -> None:
    """Replace every <!-- BEGIN name --> ... <!-- END name --> block of the two documents by the generated table."""
    import re
    for key, fn in (("supervisor_dir", "COMPARISON.md"), ("paper_dir", "METHODS_AND_RESULTS.md")):
        p = pdir(cfg, key) / fn
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8")
        for name in re.findall(r"<!-- BEGIN (\S+) -->", txt):
            body = BLOCKS[name](cfg)
            txt = re.sub(rf"(<!-- BEGIN {re.escape(name)} -->).*?(<!-- END {re.escape(name)} -->)",
                         lambda mm: f"{mm.group(1)}\n{body}\n{mm.group(2)}", txt, flags=re.S)
        p.write_text(txt, encoding="utf-8")
        print("filled", p.name, flush=True)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/p09_reports.yaml")
    ap.add_argument("--stage", choices=["tables", "refit", "sensitivity", "shap", "figures", "docs", "all"], default="all")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    if args.stage in ("tables", "all"):
        write_tables(cfg)
    if args.stage in ("refit", "sensitivity", "all"):
        sensitivity(cfg)
    if args.stage in ("refit", "shap", "all"):
        shap_refit(cfg)
    if args.stage in ("figures", "all"):
        figures(cfg)
    if args.stage in ("docs", "all"):
        fill_docs(cfg)


if __name__ == "__main__":
    main()
