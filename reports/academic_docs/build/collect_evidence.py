"""Collect every number used in the two academic DOCX documents and draw the two new figures.

Read-only with respect to the research: it reads recorded results (Phase 4 L0 task records at tag
v1.1-trackR and the committed P-09 tables) and writes only into reports/academic_docs/.
No model is trained, tuned, refitted or evaluated.

Usage (from the repository root):
    .venv/Scripts/python.exe reports/academic_docs/build/collect_evidence.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "reports" / "academic_docs"
EVID = OUT / "evidence"
FIG = OUT / "figures"
TASKS = ROOT / "data" / "interim" / "phase4" / "L0" / "tasks.jsonl"
TABLES = ROOT / "reports" / "tables"
METRICS = ["F1_macro", "Accuracy", "MAE", "R2", "RMSE"]
LABEL = {"F1_macro": "F1-macro", "Accuracy": "Accuracy", "MAE": "MAE (% VWC)", "R2": "R²", "RMSE": "RMSE (% VWC)"}
HIGHER_BETTER = {"F1_macro": True, "Accuracy": True, "MAE": False, "R2": True, "RMSE": False}
ET_BLUE = "#1f6fd1"


def et_records() -> pd.DataFrame:
    """The 125 recorded ET-level-F1 outer-fold records at L0 (5 sectors x 5 seeds x 5 folds)."""
    rows = [json.loads(line) for line in TASKS.read_text().splitlines() if line.strip()]
    d = pd.DataFrame([r for r in rows if r["algo"] == "et" and r["target"] == "level" and r["fs"] == "F1"])
    assert len(d) == 125, len(d)
    return d


def seed_level(d: pd.DataFrame) -> pd.DataFrame:
    """Seed-level CV means: mean of the 5 outer-fold scores of each (sector, seed)."""
    return d.groupby(["sector", "seed"])[METRICS + ["max_abs_err", "bias"]].mean()


def comparison(seed: pd.DataFrame) -> pd.DataFrame:
    """Published Table 3 value vs ET mean, SD, seed range; checked against the committed p9 table."""
    paper = pd.read_csv(TABLES / "p9_comparison.csv")
    out = []
    for _, r in paper.iterrows():
        s, m = int(r["sector"]), r["metric"]
        v = seed.loc[s][m]
        pub = r["published (Table 3, p. 11)"]
        pub = None if str(pub).startswith("not") else float(pub)
        mean, sd = float(v.mean()), float(v.std(ddof=1))
        assert f"{mean:.3f} ± {sd:.3f}" == r["ET-level-F1"], (s, m)       # same string as the committed table
        rec = {"sector": s, "metric": m, "published": pub, "et_mean": mean, "et_sd": sd,
               "et_seed_min": float(v.min()), "et_seed_max": float(v.max())}
        if pub is not None:
            rec["abs_diff"] = round(mean, 3) - pub
            rec["rel_diff_pct"] = (round(mean, 3) - pub) / pub * 100
            better = mean > pub if HIGHER_BETTER[m] else mean < pub
            rec["et_better"] = bool(better)
            rec["equal_at_2dp"] = bool(round(mean, 2) == pub)
            rec["published_within_seed_range"] = bool(v.min() <= pub <= v.max())
        out.append(rec)
    return pd.DataFrame(out)


def fig_table3(cmp: pd.DataFrame) -> None:
    """Published Table 3 value (diamond) vs ET-level-F1 (bar, mean ± SD over 5 seeds); no other model."""
    fig, axes = plt.subplots(1, 5, figsize=(16, 3.9))
    for ax, m in zip(axes, METRICS):
        c = cmp[cmp.metric == m].sort_values("sector")
        x = np.arange(1, 6)
        ax.bar(x, c.et_mean, yerr=c.et_sd, color=ET_BLUE, width=0.6, capsize=3, label="ET-level-F1 (ours)",
               error_kw={"elinewidth": 1})
        pub = c.published.astype(float)
        ok = pub.notna()
        ax.scatter(x[ok.values], pub[ok], marker="D", s=46, color="black", zorder=5,
                   label="Published value (Adamo et al., Table 3)")
        ax.set_title(LABEL[m] + ("" if ok.any() else "\n(not reported in the paper)"), fontsize=11)
        ax.set_xticks(x, [f"S{i}" for i in x])
        ax.set_xlabel("Sector")
        ax.grid(axis="y", alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
        if m in ("F1_macro", "Accuracy", "R2"):
            ax.set_ylim(0, 1.05)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=2, frameon=False, fontsize=10)
    fig.suptitle("Per sector: published value vs ET-level-F1 (mean ± SD over 5 seeds), 3-day grouped CV", fontsize=11)
    fig.tight_layout(rect=(0, 0.08, 1, 0.94))
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"D1_table3_published_vs_ET.{ext}", dpi=300)
    plt.close(fig)


def fig_architecture() -> None:
    """Block diagram of the implemented pipeline (no data)."""
    fig, ax = plt.subplots(figsize=(13, 5.0))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 5.0)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                                    fc=fc, ec="#333333", lw=1.1))
        ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", fontsize=10.5, weight="bold")
        ax.text(x + w / 2, y + h - 0.62, body, ha="center", va="top", fontsize=8.6, linespacing=1.35)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, lw=1.2,
                                     color="#333333"))

    grey, blue, green, amber = "#eeeeee", "#dbe9fb", "#dff3e4", "#fdf0d5"
    box(0.2, 2.75, 2.7, 1.85, "1  Input data",
        "Published preprocessed file\nper sector (10-min rows)\n15 published inputs (F0)\nincl. planned water\nwater_vol_to_24h\nTarget: target_mean_24h", grey)
    box(3.4, 2.75, 2.9, 1.85, "2  Feature builder",
        "Regular 10-min grid\n21 past-only features:\nmoisture lags, diffs,\nrolling mean/min/max, trend,\nirrigation history,\nclock & season, lagged weather", blue)
    box(6.8, 2.75, 2.7, 1.85, "3  Feature matrix F1",
        "36 inputs = 15 + 21\nNaN kept (native handling)\nno scaling\nAgronomic class of target\n(Table 2 thresholds)\nused for stratification", blue)
    box(10.0, 2.75, 2.8, 1.85, "4  Per-sector model",
        "ExtraTreesRegressor\n(one per sector S1–S5)\nsquared-error splits\nno bootstrap\nno monotone constraint\nOutput: ŷ (% VWC)", green)
    box(0.2, 0.15, 4.1, 1.85, "5  Nested grouped CV",
        "Outer: StratifiedGroupKFold(5)\non 3-day blocks, seeds 42–46\nInner: StratifiedGroupKFold(3)\nOptuna TPE, 30 trials,\nobjective = inner mean MAE\nrefit best on outer-train", amber)
    box(4.8, 0.15, 3.7, 1.85, "6  Evaluation",
        "Outer-test predictions\nMAE, RMSE, R², max |e|, bias\nF1-macro, accuracy on\n5 agronomic classes\nmean of 5 folds per seed;\nmean ± SD over 5 seeds", amber)
    box(9.0, 0.15, 3.8, 1.85, "7  Interpretation (refits)",
        "Sensitivity: +10…+180 min\nadded water → Δ prediction\n(out-of-fold, seed 42)\nTreeSHAP on 500 rows/sector\nimpurity (MDI) importance\nrecorded hyperparameters", amber)
    arrow(2.9, 3.67, 3.4, 3.67)
    arrow(6.3, 3.67, 6.8, 3.67)
    arrow(9.5, 3.67, 10.0, 3.67)
    arrow(11.4, 2.75, 11.4, 2.03)
    arrow(8.15, 2.75, 2.25, 2.03)
    arrow(4.3, 1.07, 4.8, 1.07)
    arrow(8.5, 1.07, 9.0, 1.07)
    ax.text(6.5, 4.97, "ET-level-F1: data flow from the published files to evaluated per-sector predictions",
            ha="center", va="top", fontsize=11.5, weight="bold")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"D2_architecture.{ext}", dpi=300)
    plt.close(fig)


def main() -> None:
    EVID.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    d = et_records()
    seed = seed_level(d)
    cmp = comparison(seed)
    cmp.to_csv(EVID / "doc1_published_vs_et.csv", index=False)
    extra = seed.groupby("sector")[["max_abs_err", "bias"]].agg(["mean", "std"])
    extra.columns = [f"{a}_{b}" for a, b in extra.columns]
    extra.to_csv(EVID / "et_l0_extra_metrics_by_sector.csv")
    over = seed.groupby("seed").mean()            # unweighted mean over the 5 sectors, per seed
    over.agg(["mean", "std", "min", "max"]).to_csv(EVID / "et_l0_unweighted_mean_over_sectors.csv")
    f0 = d[(d.seed == 42) & (d.fold == 0)].sort_values("sector")
    pd.DataFrame([{"sector": r.sector, "train_rows": r.train_rows, "test_rows": r.test_rows, **r.params}
                  for r in f0.itertuples()]).to_csv(EVID / "et_seed42_fold0_hyperparams.csv", index=False)
    sizes = d.groupby("sector")[["train_rows", "test_rows"]].agg(["min", "max"])
    sizes.columns = [f"{a}_{b}" for a, b in sizes.columns]
    sizes.to_csv(EVID / "et_l0_fold_sizes.csv")
    fig_table3(cmp)
    fig_architecture()
    print(cmp.round(3).to_string())
    print(extra.round(3).to_string())
    print(over.agg(["mean", "std", "min", "max"]).round(3).to_string())


if __name__ == "__main__":
    main()
