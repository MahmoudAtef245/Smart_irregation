"""Phase 8 step 8.2: the paper figures (reports/paper/phase8/figures/*.png at 300 dpi + .pdf) and captions.md.

    python -m src.viz.phase8_figures

Reads only the paper tables written by ``src.evaluation.phase8_paper`` (reports/paper/phase8/), the recorded
out-of-fold predictions (predicted vs observed) and the published files (data overview). Trains nothing.

Format (P8 §3, P8-D20, P8-D28): single-column width 89 mm or double-column 183 mm, fonts >= 7 pt, Okabe-Ito
colour-blind-safe palette with one fixed colour per configuration, Persist-24h grey and dashed, error bars = SD over
seeds, no figure numbers inside the images or in the file names.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import matplotlib.transforms  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.evaluation.phase8_paper import (CLASS_NAMES, ENS, ETM, NAMES, P24, P_GR, P_PG, PL, RES24, W_GR,  # noqa: E402
                                         W_PG, paper_dir)
from src.utils import PROJECT_ROOT, load_config  # noqa: E402

MM = 1 / 25.4
SINGLE, DOUBLE = 89 * MM, 183 * MM
OKABE_ITO = {"black": "#000000", "orange": "#E69F00", "sky blue": "#56B4E9", "bluish green": "#009E73",
             "yellow": "#F0E442", "blue": "#0072B2", "vermillion": "#D55E00", "reddish purple": "#CC79A7"}
GREY = "#999999"
COLOR = {RES24: OKABE_ITO["blue"], ETM: OKABE_ITO["vermillion"], ENS: OKABE_ITO["reddish purple"],
         NAMES["B"]: OKABE_ITO["bluish green"], NAMES["A"]: OKABE_ITO["orange"],
         NAMES["Ridge-Eng"]: OKABE_ITO["sky blue"], NAMES["Ridge-Base"]: OKABE_ITO["yellow"],
         P24: GREY, PL: GREY, "observed": OKABE_ITO["black"]}
SIBLING = {NAMES["D"]: ETM, NAMES["F"]: NAMES["B"]}          # unconstrained models: their constrained sibling's colour
MARKER = {RES24: "o", ETM: "s", ENS: "D", NAMES["B"]: "^", NAMES["A"]: "v", NAMES["Ridge-Eng"]: "P",
          NAMES["Ridge-Base"]: "X"}
MODELS7 = [RES24, ETM, ENS, NAMES["B"], NAMES["A"], NAMES["Ridge-Eng"], NAMES["Ridge-Base"]]
FIGS: dict[str, str] = {}                                    # file stem -> caption


def style() -> None:
    plt.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white", "axes.edgecolor": "#888888",
        "axes.labelcolor": "#222222", "axes.titlesize": 8, "axes.labelsize": 7.5, "axes.grid": True,
        "grid.color": "#e6e6e6", "grid.linewidth": 0.5, "axes.spines.top": False, "axes.spines.right": False,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False,
        "font.size": 7, "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
        "lines.linewidth": 1.0, "savefig.bbox": "tight", "pdf.fonttype": 42})


def save(fig: plt.Figure, cfg: dict, stem: str, caption: str) -> None:
    d = PROJECT_ROOT / cfg["phase8"]["paper"]["fig_dir"]
    d.mkdir(parents=True, exist_ok=True)
    fig.savefig(d / f"{stem}.png", dpi=300)
    fig.savefig(d / f"{stem}.pdf")
    plt.close(fig)
    FIGS[stem] = caption


def tbl(cfg: dict, name: str) -> pd.DataFrame:
    return pd.read_csv(paper_dir(cfg) / f"{name}.csv")


def baseline_lines(ax, x0: float, x1: float, v24: float, vl: float | None) -> None:
    ax.hlines(v24, x0, x1, colors=GREY, linestyles="--", lw=1.1, zorder=1)
    if vl is not None:
        ax.hlines(vl, x0, x1, colors=GREY, linestyles=":", lw=1.1, zorder=1)


# ============================================================================================ figures
def fig_soil_moisture(cfg: dict) -> None:
    from src.models.phase7 import get_data
    fig, axes = plt.subplots(5, 1, figsize=(DOUBLE, 150 * MM), sharex=True)
    for ax, s in zip(axes, cfg["sectors"]):
        df = get_data(cfg, s, "F1")["df"]
        ts = pd.to_datetime(df["ts"])
        ax.plot(ts, df["soil_moisture"], color=OKABE_ITO["blue"], lw=0.4, rasterized=True)
        for k, v in cfg["thresholds"][s].items():
            ax.axhline(v, color=GREY, lw=0.5, ls="--")
            ax.text(1.003, v, k, transform=ax.get_yaxis_transform(), fontsize=7, va="center", color="#555555")
        ax.set_ylabel(f"S{s} (% VWC)")
        ax.set_ylim(0, 100)
    axes[-1].set_xlabel("date (2025)")
    save(fig, cfg, "soil_moisture_by_sector",
         "Soil moisture (% VWC) of every row of the published preprocessed file, per sector (S1–S5). Dashed lines: "
         "the sector thresholds PWP, MADP, FC and SP from the dataset documentation, which define the five classes "
         "Danger, Stress, Optimal, Excess and Saturation. Sector 3 ends in late June (probe failure, as documented "
         "with the dataset).")


def fig_mae_r2(cfg: dict) -> None:
    sv = tbl(cfg, "summary_all")
    fig, axes = plt.subplots(2, 2, figsize=(DOUBLE, 120 * MM), gridspec_kw={"width_ratios": [4, 5]})
    for row, metric in enumerate(["MAE", "R2"]):
        for col, (prot, secs) in enumerate([(P_PG, ["1", "2", "4", "5"]), (P_GR, ["1", "2", "3", "4", "5"])]):
            ax = axes[row, col]
            g = sv[(sv["protocol"] == prot) & (sv["metric"] == metric)]
            w = 0.8 / len(MODELS7)
            for i, s in enumerate(secs):
                neg = []
                for j, m in enumerate(MODELS7):
                    r = g[(g["sector"] == s) & (g["model"] == m)]
                    if r.empty:
                        continue
                    x, mu, sd = i - 0.4 + (j + 0.5) * w, r["mean"].iloc[0], r["sd"].iloc[0]
                    if metric == "R2" and mu < 0:
                        neg.append(f"{m} {mu:.2f}".replace("-", "−", 1) if False else f"{m} \u2212{abs(mu):.2f}")
                        continue
                    ax.errorbar(x, mu, yerr=sd, fmt=MARKER[m], ms=3.2, color=COLOR[m], mec="#333333" if
                                m == NAMES["Ridge-Base"] else COLOR[m], mew=0.4, capsize=1.5, lw=0.8,
                                label=m if (i == 0 and row == 0 and col == 0) else None, zorder=3)
                b24 = g[(g["sector"] == s) & (g["model"] == P24)]["mean"].iloc[0]
                bl = g[(g["sector"] == s) & (g["model"] == PL)]["mean"].iloc[0]
                if metric == "R2":
                    neg += [f"{n} \u2212{abs(v):.2f}" for n, v in ((P24, b24), (PL, bl)) if v < 0]
                    if neg:
                        ax.text(i + 0.5, 0.01, "R² below 0 in S" + s + ":\n" + "\n".join(neg), fontsize=7,
                                color="#555555", ha="left", va="bottom")
                    baseline_lines(ax, i - 0.45, i + 0.45, b24 if b24 >= 0 else np.nan, bl if bl >= 0 else None)
                else:
                    baseline_lines(ax, i - 0.45, i + 0.45, b24, bl)
            ax.set_xticks(range(len(secs)), [f"S{s}" for s in secs])
            ax.set_xlim(-0.55, len(secs) - 0.45)
            if metric == "MAE":
                ax.set_yscale("log")
                ax.yaxis.set_major_locator(matplotlib.ticker.FixedLocator([0.5, 1, 2, 3, 4, 6, 10, 15]))
                ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
                ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
                ax.set_ylabel("MAE (% VWC, log scale)")
            else:
                ax.set_ylim(0.0, 1.02)
                ax.set_ylabel("R²")
            ax.set_title(("purged CV (primary)" if col == 0 else "grouped CV (standard but optimistic)")
                         + ", seeds 42–46")
            ax.grid(axis="x", visible=False)
    h, lab = axes[0, 0].get_legend_handles_labels()
    h += [plt.Line2D([], [], color=GREY, ls="--"), plt.Line2D([], [], color=GREY, ls=":")]
    lab += [P24, PL]
    fig.legend(h, lab, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout()
    save(fig, cfg, "mae_r2_by_model_and_sector",
         f"MAE (top, log scale) and R² (bottom) per model and sector, mean ± SD over seeds 42–46 of the fold-mean "
         f"metric. Left: purged CV (primary protocol; sector 3 not estimable under the purge). Right: grouped CV "
         f"(standard but optimistic). {RES24} is the main model, {ETM} the main comparison model; {ENS} is the "
         f"candidate selected by the pre-registered Phase 7 rule (post hoc). Grey dashed line: {P24}; grey dotted "
         f"line: {PL} (no training, identical under both protocols). R² values below 0 are listed as text in "
         f"the panel. Source: summary_all.csv.")


def fig_effects(cfg: dict) -> None:
    ab = tbl(cfg, "ablation_effects")
    eff = [("feature effect, XGB-M (XGB-Eng-M − XGB-Base-M)", "features\n(XGB-Eng-M − XGB-Base-M)"),
           ("algorithm effect, monotone, F1 inputs (ET-Eng-M − XGB-Eng-M)", "algorithm\n(ET-Eng-M − XGB-Eng-M)"),
           ("residual target over the 24-h mean (ET-Eng-M-Res24 − ET-Eng-M)", "residual target\n(Res24 − ET-Eng-M)")]
    mk = {1: "o", 2: "s", 3: "^", 4: "D", 5: "v"}
    fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 62 * MM), sharey=True)
    for ax, prot, title in [(axes[0], P_PG, "purged CV (primary)"), (axes[1], P_GR, "grouped CV")]:
        g = ab[(ab["protocol"] == prot) & (ab["metric"] == "MAE")]
        for k, (e, lab) in enumerate(eff):
            ge = g[g["effect"] == e]
            for _, r in ge.iterrows():
                off = (int(r["sector"]) - 3) * 0.1
                ax.errorbar(r["mean_diff"], k + off, xerr=r["sd_diff"], fmt=mk[int(r["sector"])], ms=3.5,
                            color="#333333", mfc="white", capsize=1.5, lw=0.7,
                            label=f"S{int(r['sector'])}" if k == 0 and prot == P_GR else None)
        ax.axvline(0, color=GREY, lw=0.8)
        ax.set_yticks(range(len(eff)), [lab for _, lab in eff])
        ax.set_xlabel("MAE difference (% VWC); < 0 favours the first model")
        ax.set_title(title + ", seeds 42–46")
        ax.invert_yaxis()
    fig.legend(*axes[1].get_legend_handles_labels(), loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.08))
    fig.tight_layout()
    save(fig, cfg, "feature_vs_algorithm_effect",
         "Seed-paired MAE differences per sector (mean ± SD over seeds 42–46): the feature effect (engineered "
         "inputs, XGB-Eng-M − XGB-Base-M), the algorithm effect (monotone Extra Trees vs monotone XGBoost on the "
         f"same inputs, ET-Eng-M − XGB-Eng-M) and the residual target ({RES24} − {ETM}). Left: purged CV "
         "(sectors 1, 2, 4, 5); right: grouped CV (sectors 1–5). Negative values favour the first model. "
         "Source: ablation_effects.csv.")


def fig_water_constraint(cfg: dict) -> None:
    w = tbl(cfg, "water_response")
    w = w[(w["protocol"] == W_GR)]
    pairs = [(ETM, "-", "o"), (NAMES["D"], "--", "o"), (NAMES["B"], "-", "^"), (NAMES["F"], "--", "^")]
    fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 62 * MM))
    for m, ls, mk in pairs:
        g = w[w["model"] == m].groupby("minutes")
        c = COLOR[SIBLING.get(m, m)]
        mfc = c if ls == "-" else "white"
        axes[0].plot(g["share_negative_pct"].mean().index, g["share_negative_pct"].mean(), ls=ls, marker=mk,
                     color=c, mfc=mfc, ms=3.5, label=m)
        axes[1].plot(g["median"].mean().index, g["median"].mean(), ls=ls, marker=mk, color=c, mfc=mfc, ms=3.5,
                     label=m)
    axes[0].set_ylabel("test rows with a negative response (%)")
    axes[1].set_ylabel("median predicted change (% VWC)")
    for ax in axes:
        ax.set_xlabel("added irrigation (min at 1.1 L/min)")
        ax.set_xticks([10, 30, 60, 120, 180])
    axes[0].legend(loc="center right")
    fig.tight_layout()
    save(fig, cfg, "water_response_constrained_vs_unconstrained",
         "Response of the predicted soil moisture to added planned irrigation, constrained (solid, filled markers) "
         "vs unconstrained models (dashed, open markers; drawn in the colour of their constrained counterpart). "
         "Left: share of test rows in which more water lowers the prediction; right: median predicted change. "
         "Both are means over sectors 1–5 of the per-sector values. Refits of the seed-42 grouped-CV fold models "
         "(Kaggle), each reproducing its recorded test predictions exactly. Source: water_response.csv.")


def fig_pred_obs(cfg: dict) -> None:
    from src.evaluation.phase7_store import read_all
    from src.models.phase7 import get_data
    seed = cfg["phase8"]["paper"]["refit_seed"]
    recs = [r for r in read_all(cfg, ["E-res-pg", "E-pg"]) if r["seed"] == seed]
    fm = tbl(cfg, "fold_metrics_all")
    fm = fm[(fm["protocol"] == P_PG) & (fm["seed"] == seed)]
    secs = cfg["phase8"]["pg_sectors"]
    fig, axes = plt.subplots(2, 4, figsize=(DOUBLE, 95 * MM))
    for row, (cid, m) in enumerate([("E-res-pg", RES24), ("E-pg", ETM)]):
        for col, s in enumerate(secs):
            ax = axes[row, col]
            rr = sorted([r for r in recs if r["config"] == cid and r["sector"] == s], key=lambda r: r["fold"])
            te = np.concatenate([np.asarray(r["te"], int) for r in rr])
            if len(np.unique(te)) != len(te):
                raise SystemExit(f"{cid} S{s}: a row is predicted more than once")
            p = np.concatenate([np.asarray(r["p"], float) for r in rr])
            y = np.asarray(get_data(cfg, s, "F1")["y"], float)[te]
            ax.scatter(y, p, s=0.6, color=COLOR[m], alpha=0.25, lw=0, rasterized=True)
            lo, hi = np.nanmin([y.min(), p.min()]), np.nanmax([y.max(), p.max()])
            ax.plot([lo, hi], [lo, hi], color="#333333", lw=0.7)
            g = fm[(fm["model"] == m) & (fm["sector"] == s)]
            ax.text(0.04, 0.96, f"MAE {g['MAE'].mean():.2f}\nR² {g['R2'].mean():.3f}", transform=ax.transAxes,
                    va="top", fontsize=7)
            ax.set_title(f"{m}, S{s}" if col == 0 else f"S{s}")
            if row == 1:
                ax.set_xlabel("observed target (% VWC)")
            if col == 0:
                ax.set_ylabel("predicted (% VWC)")
    fig.tight_layout()
    save(fig, cfg, "predicted_vs_observed_res24_and_et_eng_m",
         f"Predicted vs observed target (mean soil moisture of the next 144 rows, % VWC), out of fold: purged CV, "
         f"seed {seed}, where every row is predicted exactly once by the fold model that did not see it. Top: "
         f"{RES24} (main model); bottom: {ETM}. Line: y = x. MAE and R² are the fold means of seed {seed}. "
         f"Recorded predictions (no refit). Sector 3 is not estimable under the purge.")


def fig_shap(cfg: dict) -> None:
    sh = tbl(cfg, "shap_importance")
    ident = tbl(cfg, "shap_refit_identity")
    fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 80 * MM))
    mk = {"1": "o", "2": "s", "4": "D", "5": "v"}
    for ax, m in zip(axes, [RES24, ETM]):
        ov = sh[(sh["model"] == m) & (sh["sector"] == "1,2,4,5")].nsmallest(12, "rank")
        feats = list(ov["feature"])
        ax.barh(range(len(feats)), ov["mean_abs_shap"], color=COLOR[m], alpha=0.85, height=0.7)
        for s, k in mk.items():
            ps = sh[(sh["model"] == m) & (sh["sector"] == s)].set_index("feature")["mean_abs_shap"]
            ax.plot([ps.get(f, np.nan) for f in feats], range(len(feats)), k, ms=2.8, mfc="white", mec="#333333",
                    mew=0.6, ls="none", label=f"S{s}")
        ax.set_yticks(range(len(feats)), feats)
        ax.invert_yaxis()
        ax.set_xlabel("mean |SHAP| (% VWC)")
        ax.set_title(m + (" (tree part: residual over the 24-h mean)" if m == RES24 else ""))
    axes[1].legend(loc="lower right")
    fig.tight_layout()
    plat = "; ".join(f"{NAMES['E-res' if c == 'E-res-pg' else 'E']} on the {p}"
                     + (" (its laptop refits did not all reproduce their records, so the laptop result is not used)"
                        if p == "kaggle" else "")
                     for c, p in ident.groupby("config")["platform"].first().items())
    plat = plat.replace("the kaggle", "Kaggle")
    g = sh[sh["sector"] == "1,2,4,5"].groupby("model")["mean_abs_shap"]
    r_top, r_sum = g.max()[ETM] / g.max()[RES24], g.sum()[ETM] / g.sum()[RES24]
    save(fig, cfg, "shap_importance_res24_and_et_eng_m",
         f"Global SHAP importance (mean |SHAP|) of the 12 most important inputs, purged CV, seed-42 fold models; "
         f"bars: unweighted mean over sectors 1, 2, 4, 5; markers: per sector. Left: {RES24} — the explained output "
         f"is its tree part, i.e. the residual over the 24-h mean o(t), which itself is not attributed. Right: "
         f"{ETM}. The left panel explains only the correction on top of the 24-h mean, which is why its scale is "
         f"about seven to ten times smaller ({ETM} / {RES24}: largest input {r_top:.1f}, sum over all inputs "
         f"{r_sum:.1f}); the x-axes differ. TreeExplainer on up to 500 test rows per fold (numpy default_rng(42)). Refit note: all "
         f"{len(ident)} fold models were refitted from their recorded hyperparameters and reproduce their recorded "
         f"test predictions exactly (max |refit − record| = {ident['max_abs_diff_vs_recorded'].max():.0e}); "
         f"refitted {plat}. Source: shap_importance.csv.")


def fig_purged_vs_grouped(cfg: dict) -> None:
    sv = tbl(cfg, "summary_all")
    g = sv[(sv["metric"] == "MAE") & (sv["sector"] == "1,2,4,5")]
    fig, ax = plt.subplots(figsize=(SINGLE, 70 * MM))
    for i, m in enumerate(MODELS7):
        a = g[(g["model"] == m) & (g["protocol"] == P_GR)].iloc[0]
        b = g[(g["model"] == m) & (g["protocol"] == P_PG)].iloc[0]
        ax.plot([a["mean"], b["mean"]], [i, i], color=COLOR[m], lw=1.0)
        ax.errorbar(a["mean"], i, xerr=a["sd"], fmt=MARKER[m], mfc="white", mec=COLOR[m], color=COLOR[m], ms=4,
                    capsize=1.5, lw=0.7)
        ax.errorbar(b["mean"], i, xerr=b["sd"], fmt=MARKER[m], color=COLOR[m],
                    mec="#333333" if m == NAMES["Ridge-Base"] else COLOR[m], ms=4, capsize=1.5, lw=0.7)
    p24 = g[(g["model"] == P24) & (g["protocol"] == P_PG)]["mean"].iloc[0]
    ax.axvline(p24, color=GREY, ls="--", lw=1.1)
    ax.text(p24, -0.75, f" {P24}", color="#555555", fontsize=7, ha="left", va="center")
    ax.set_yticks(range(len(MODELS7)), MODELS7)
    ax.set_xlabel("MAE (% VWC), mean of sectors 1, 2, 4, 5")
    ax.plot([], [], "o", mfc="white", mec="#333333", label="grouped CV")
    ax.plot([], [], "o", color="#333333", label="purged CV")
    ax.set_ylim(len(MODELS7) - 0.5, -1.1)
    ax.legend(loc="center right")
    fig.tight_layout()
    msg = pd.read_csv(cfg["paths"]["tables_dir"] / "phase8_81b_messages.csv")
    kept = msg.loc[msg["quantity"].str.startswith("purged runs: share of the outer training rows"), "value"].iloc[0]
    save(fig, cfg, "purged_vs_grouped_mae",
         f"MAE under grouped CV (open markers) and purged CV (filled markers), unweighted mean of sectors 1, 2, 4, 5, "
         f"mean ± SD over seeds 42–46. Grey dashed line: {P24} (no training, so the same under both protocols). "
         f"The purge keeps {kept} % of the outer training rows (mean [min, max] over purged tasks), so part of every rise may come from less "
         f"training data; the residual model {RES24} loses the same share of rows but its error rises much less, "
         f"which suggests — it does not prove — that most of {ETM}'s rise comes from leakage. Source: "
         f"purged_vs_grouped.csv, summary_all.csv.")


def fig_per_class(cfg: dict) -> None:
    pc = tbl(cfg, "per_class_f1")
    secs = cfg["phase8"]["pg_sectors"]
    fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 55 * MM), sharey=True)
    for ax, s in zip(axes, secs):
        g = pc[pc["sector"] == s]
        cls = [c for c in CLASS_NAMES if c in set(g["class"])]
        for j, m in enumerate([RES24, ETM]):
            gm = g[g["model"] == m].set_index("class").reindex(cls)
            ax.bar(np.arange(len(cls)) + (j - 0.5) * 0.38, gm["f1_mean"], width=0.36, yerr=gm["f1_sd"],
                   color=COLOR[m], capsize=1.2, error_kw={"lw": 0.6}, label=m)
        ax.set_xticks(range(len(cls)), cls, rotation=45, ha="right")
        ax.set_title(f"S{s}")
        ax.set_ylim(0, 1.05)
    axes[0].set_ylabel("F1 of the class")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))
    save(fig, cfg, "per_class_f1_res24_and_et_eng_m",
         f"Per-class F1 under purged CV (seeds 42–46; fold value, mean over the folds where the class is a label, "
         f"then mean ± SD over seeds), {RES24} vs {ETM}, sectors 1, 2, 4, 5. Classes absent from a sector's target "
         f"are not shown. A class with no rows in a fold's purged training rows cannot be predicted from that fold "
         f"(rare_class_training_rows.csv). Source: per_class_f1.csv.")


def fig_confusion(cfg: dict) -> None:
    cm = tbl(cfg, "confusion_purged")
    secs = cfg["phase8"]["pg_sectors"]
    fig, axes = plt.subplots(2, 4, figsize=(DOUBLE, 88 * MM))
    for row, m in enumerate([RES24, ETM]):
        for col, s in enumerate(secs):
            ax = axes[row, col]
            g = cm[(cm["model"] == m) & (cm["sector"] == s)]
            tot = g.groupby("true")["count"].sum()
            cls = [c for c in CLASS_NAMES if tot.get(c, 0) > 0 or g.loc[g["pred"] == c, "count"].sum() > 0]
            M = g.pivot(index="true", columns="pred", values="row share").reindex(index=cls, columns=cls)
            ax.imshow(M.fillna(0).to_numpy(), cmap="Blues", vmin=0, vmax=1)
            for a in range(len(cls)):
                for b in range(len(cls)):
                    v = M.iloc[a, b]
                    if np.isfinite(v) and v >= 0.005:
                        ax.text(b, a, f"{100 * v:.0f}", ha="center", va="center", fontsize=7,
                                color="white" if v > 0.6 else "#222222")
            ax.set_xticks(range(len(cls)), [c[:3] for c in cls], rotation=90 if len(cls) > 4 else 0)
            ax.set_yticks(range(len(cls)), [f"{c[:3]} (n={int(tot.get(c, 0)):,})" for c in cls])
            ax.grid(False)
            ax.set_title(f"{m}, S{s}" if col == 0 else f"S{s}")
            if row == 1:
                ax.set_xlabel("predicted class")
            if col == 0:
                ax.set_ylabel("true class")
    fig.tight_layout()
    save(fig, cfg, "confusion_matrices_res24_and_et_eng_m",
         f"Confusion matrices of the agronomic classes under purged CV, pooled over the outer folds of seeds 42–46 "
         f"(each row counted once per seed), row-normalised (%; cells below 0.5 % blank). Top: {RES24}; bottom: "
         f"{ETM}. n = rows of the true class over the five seeds. Class abbreviations: Dan = Danger, Str = Stress, "
         f"Opt = Optimal, Exc = Excess, Sat = Saturation. Recorded predictions (no refit). Source: "
         f"confusion_purged.csv.")


def fig_water_observed(cfg: dict) -> None:
    w = tbl(cfg, "water_response")
    b = tbl(cfg, "observed_irrigation_bins")
    secs = cfg["phase8"]["pg_sectors"]
    fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 62 * MM))
    for ax, s in zip(axes, secs):
        for m in [RES24, ETM]:
            for prot, ls, mfc in [(W_PG, "-", None), (W_GR, "--", "white")]:
                g = w[(w["model"] == m) & (w["protocol"] == prot) & (w["sector"] == s)].sort_values("minutes")
                ax.plot(g["minutes"], g["median"], ls=ls, marker=MARKER[m], ms=3, color=COLOR[m],
                        mfc=mfc or COLOR[m], label=f"{m}, {prot}")
        o = b[(b["sector"] == s) & b["compared"]]
        ax.errorbar(o["compared with (min)"], o["observed effect"],
                    yerr=[o["observed effect"] - o["observed q1 − reference"],
                          o["observed q3 − reference"] - o["observed effect"]],
                    fmt="D", ms=3.5, color=COLOR["observed"], capsize=1.5, lw=0.7, label="observed (median, IQR)")
        tr = matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes)
        for _, r in o.iterrows():
            ax.text(r["compared with (min)"], 1.0, f"{int(r['events'])}", transform=tr, ha="center", va="bottom",
                    fontsize=7, color="#444444")
        ax.axhline(0, color=GREY, lw=0.6)
        ax.set_xticks([10, 30, 60, 120, 180])
        ax.set_title(f"S{s}", pad=11)
        ax.set_xlabel("added irrigation (min)")
    axes[0].set_ylabel("change in 24-h mean soil moisture (% VWC)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout()
    save(fig, cfg, "water_response_purged_grouped_observed",
         f"Predicted rise of the target when planned irrigation is added (median over all test rows of the refitted "
         f"fold models; solid: purged CV, seed 47; dashed, open markers: grouped CV, seed 42) for {RES24} and "
         f"{ETM}, next to the observed change after irrigation events (black diamonds: median, bars: interquartile "
         f"range; numbers above each panel = events in the bin). Observed effect = median change of the 144-row mean soil moisture after the events "
         f"of a volume bin minus the median drift of rows without planned water; bins (litres): (0, 22], (22, 49.5], "
         f"(49.5, 99], (99, 165], (165, 231], drawn at +10, +30, +60, +120 and +180 min × 1.1 L/min; bins with "
         f"fewer than 5 events are not shown. The observed changes are noisy, are not adjusted for the conditions "
         f"under which irrigation was applied, and do not grow with volume: they are a plausibility reference, not "
         f"ground truth. The monotone constraint guarantees the direction of the response; its magnitude is not "
         f"reliably identified from these observational data. Refit note: every refit reproduces its recorded test "
         f"predictions exactly (Kaggle). Sector 3 has no usable reference and is not estimable under the purge. "
         f"Source: water_response.csv, observed_irrigation_bins.csv, water_response_vs_observed.csv.")


def write_captions(cfg: dict) -> None:
    d = PROJECT_ROOT / cfg["phase8"]["paper"]["fig_dir"]
    pal = "\n".join(f"| {m} | {COLOR[m]} | {'dashed' if m == P24 else 'dotted' if m == PL else 'solid'} |"
                    for m in [RES24, ETM, ENS, NAMES['B'], NAMES['A'], NAMES['Ridge-Eng'], NAMES['Ridge-Base'], P24,
                              PL])
    txt = ["# Figure captions (step 8.2)\n",
           "Figures: `<name>.png` (300 dpi) and `<name>.pdf`. No figure numbers are used in the images or the file "
           "names; numbering is left to the manuscript.\n",
           "## Colours (Okabe–Ito, colour-blind safe; one fixed colour per configuration)\n",
           "| configuration | colour | line |\n|---|---|---|\n" + pal,
           f"\nUnconstrained models ({NAMES['D']}, {NAMES['F']}) use their constrained counterpart's colour with "
           "dashed lines and open markers. Observed data: black. Protocols: purged CV = filled markers / solid "
           "lines, grouped CV = open markers / dashed lines where both appear.\n"]
    for stem, cap in FIGS.items():
        txt += [f"\n## `{stem}`\n", cap + "\n"]
    (d / "captions.md").write_text("\n".join(txt), encoding="utf-8")


def run(cfg: dict) -> None:
    style()
    for f in (fig_soil_moisture, fig_mae_r2, fig_effects, fig_water_constraint, fig_pred_obs, fig_shap,
              fig_purged_vs_grouped, fig_per_class, fig_confusion, fig_water_observed):
        f(cfg)
        print("figure:", list(FIGS)[-1], flush=True)
    write_captions(cfg)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    a = ap.parse_args(argv)
    run(load_config(a.config))


if __name__ == "__main__":
    main()
