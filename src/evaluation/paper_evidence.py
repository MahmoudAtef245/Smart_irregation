"""Phase 5 (P-00): the numbers the paper may use, built only from the recorded Phase 4 results.

Nothing is trained, tuned or re-run. Every number comes from the Phase 4 task records
(`data/interim/phase4/{L0,L1}/tasks.jsonl`, tag v1.1-trackR) or from the Phase 0 audit tables.

Outputs (reports/tables/):
    p5_et_L1.csv                 ET-level-F1 under purged CV (L1): per sector + unweighted mean over sectors   [paper-safe, headline]
    p5_persistence_L1.csv        persistence on the same L1 folds, and ET's skill against it                    [paper-safe]
    p5_et_L0_vs_L1.csv           ET under the leaky 3-day group CV (L0) next to L1                              [paper-safe ONLY with the leak explanation]
    p5_xgb_L1.csv                XGB-level-F1 under L1                                                           [paper-safe, optional second model]
    p5_et_hyperparams_L1.csv     ET search space and the tuned values over the 125 L1 outer-fold fits            [paper-safe]
    p5_dataset.csv               rows, dates and how often the 144-row window spans exactly 24 h, per sector     [paper-safe]
    p5_evidence_tables.md        all of the above as markdown, each table with its label

Usage:
    python -m src.evaluation.paper_evidence --config configs/phase4.yaml
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.data.load import feature_sets, load_published
from src.evaluation.phase4_tables import load_level
from src.models.phase4 import PERSIST, read_tasks
from src.utils import load_config

METRICS = ["MAE", "RMSE", "R2", "F1_macro", "Accuracy", "max_abs_err", "bias"]
ET = ("et", "level", "F1")
XGB = ("xgb", "level", "F1")


def seed_units(cfg: dict, level: str, conf: tuple[str, str, str]) -> pd.DataFrame:
    """Seed-level CV means (mean of the 5 outer-fold scores, R-22) of one configuration, all metrics.
    Persistence at L1 is not a recorded task; it comes from ``load_level`` (computed on the recorded folds,
    R-53), which carries the five main metrics only."""
    t = read_tasks(cfg, level)
    t = t[(t["algo"] == conf[0]) & (t["target"] == conf[1]) & (t["fs"] == conf[2])]
    if len(t):
        g = t.groupby(["sector", "seed"])
        u = g[METRICS].mean()
        assert (g.size() == cfg["cv"]["n_splits"]).all()
        return u.reset_index()
    u = load_level(cfg, level)
    u = u[(u["algo"] == conf[0]) & (u["target"] == conf[1]) & (u["fs"] == conf[2])]
    return u[["sector", "seed"] + [m for m in METRICS if m in u.columns]].reset_index(drop=True)


def summary(cfg: dict, u: pd.DataFrame) -> pd.DataFrame:
    """Per sector: mean ± std over the 5 seeds. Last row: per seed the unweighted mean over the 5 sectors,
    then mean ± std and the range over the 5 seeds."""
    ms = [m for m in METRICS if m in u.columns]
    rows = []
    for s in cfg["sectors"]:
        g = u[u["sector"] == s]
        rows.append({"sector": f"S{s}", **{m: f"{g[m].mean():.3f} ± {g[m].std(ddof=1):.3f}" for m in ms}})
    per_seed = u.groupby("seed")[ms].mean()          # unweighted over sectors, per seed
    rows.append({"sector": "mean (unweighted over 5 sectors)",
                 **{m: f"{per_seed[m].mean():.3f} ± {per_seed[m].std(ddof=1):.3f} "
                       f"(range over 5 seeds {per_seed[m].min():.3f} to {per_seed[m].max():.3f})" for m in ms}})
    return pd.DataFrame(rows)


def skill_table(cfg: dict, et: pd.DataFrame, pe: pd.DataFrame) -> pd.DataFrame:
    """ET against persistence at L1, per sector: paired MAE difference per seed and skill = 1 − MAE/MAE_pers."""
    rows = []
    for s in cfg["sectors"]:
        a = et[et["sector"] == s].set_index("seed")["MAE"]
        b = pe[pe["sector"] == s].set_index("seed")["MAE"].reindex(a.index)
        d = a - b
        rows.append({"sector": f"S{s}", "ET MAE": round(a.mean(), 3), "persistence MAE": round(b.mean(), 3),
                     "ET − persistence (mean over 5 seeds)": round(d.mean(), 3),
                     "range over 5 seeds": f"{d.min():+.3f} to {d.max():+.3f}",
                     "ET better in all 5 seeds": "yes" if (d < 0).all() else f"no ({int((d < 0).sum())}/5)",
                     "skill 1 − MAE/MAE_pers": round(1 - a.mean() / b.mean(), 3)})
    return pd.DataFrame(rows)


def l0_vs_l1(cfg: dict, l0: pd.DataFrame, l1: pd.DataFrame) -> pd.DataFrame:
    """ET MAE and R² under L0 (leaky) and L1 (purged), per sector and unweighted mean over sectors."""
    rows = []
    for s in list(cfg["sectors"]) + ["mean"]:
        def val(u: pd.DataFrame, m: str) -> float:
            return float(u.groupby("seed")[m].mean().mean()) if s == "mean" else float(u[u["sector"] == s][m].mean())
        rows.append({"sector": "mean (unweighted over 5 sectors)" if s == "mean" else f"S{s}",
                     "MAE L0 (leaky, do not cite alone)": round(val(l0, "MAE"), 3), "MAE L1 (purged)": round(val(l1, "MAE"), 3),
                     "R² L0 (leaky, do not cite alone)": round(val(l0, "R2"), 3), "R² L1 (purged)": round(val(l1, "R2"), 3)})
    return pd.DataFrame(rows)


def hyperparams(cfg: dict) -> pd.DataFrame:
    """ET search space (src/models/zoo.suggest, unchanged since Phase 2) and the tuned values over the 125 L1 fits."""
    space = {"n_estimators": "100–500, step 50", "max_depth": "3–16", "min_samples_leaf": "1–50 (log scale)",
             "max_features": "0.3–1.0 (fraction of inputs)"}
    t = read_tasks(cfg, "L1")
    t = t[(t["algo"] == ET[0]) & (t["target"] == ET[1]) & (t["fs"] == ET[2])]
    p = pd.DataFrame(list(t["params"]))
    return pd.DataFrame([{"hyperparameter": k, "search space": v, "tuned min": round(p[k].min(), 3),
                          "tuned median": round(p[k].median(), 3), "tuned max": round(p[k].max(), 3),
                          "fits": len(p)} for k, v in space.items()])


def dataset(cfg: dict) -> pd.DataFrame:
    """Rows and dates of the published preprocessed files, and how often row i+144 lies exactly 24 h after
    row i (Phase 0 audit, reports/tables/00_realised_horizon_rows.csv)."""
    h = pd.read_csv(cfg["paths"]["tables_dir"] / "00_realised_horizon_rows.csv").set_index("sector")
    rows = []
    for s in cfg["sectors"]:
        d = load_published(cfg, s)
        rows.append({"sector": f"S{s}", "rows": len(d), "first row": str(d["ts"].min()), "last row": str(d["ts"].max()),
                     "% rows where row i+144 is exactly 24 h later": h.loc[s, "pct_exactly_24h"],
                     "median span to row i+144 (h)": round(h.loc[s, "median_h"], 1),
                     "90th percentile span (h)": round(h.loc[s, "p90_h"], 1)})
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase4.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    T = cfg["paths"]["tables_dir"]
    et1, et0 = seed_units(cfg, "L1", ET), seed_units(cfg, "L0", ET)
    pe1 = seed_units(cfg, "L1", (PERSIST, "level", "F0"))
    xg1 = seed_units(cfg, "L1", XGB)
    out = {
        "p5_et_L1": (summary(cfg, et1), "PAPER-SAFE (headline). ET-level-F1, purged grouped CV (L1), nested tuning. "
                     "Mean ± std over 5 seeds of the seed-level CV mean (mean of 5 outer folds). MAE, RMSE, max |error| "
                     "and bias in % VWC; bias = mean(predicted − true). F1-macro and accuracy on the 5 agronomic classes."),
        "p5_persistence_L1": (summary(cfg, pe1), "PAPER-SAFE. Persistence (ŷ = moisture at row i, no training) on the "
                              "same L1 test folds; same aggregation. On the published 144-row window target."),
        "p5_et_skill_L1": (skill_table(cfg, et1, pe1), "PAPER-SAFE. ET against persistence at L1, on the published "
                           "144-row window target, paired on the same folds."),
        "p5_et_L0_vs_L1": (l0_vs_l1(cfg, et0, et1), "PAPER-SAFE ONLY WITH THE LEAK EXPLANATION, L1 beside it (P-00). "
                           "L0 = the 3-day group CV, whose test rows sit next to training rows from neighbouring blocks."),
        "p5_xgb_L1": (summary(cfg, xg1), "PAPER-SAFE, OPTIONAL second model. XGB-level-F1 under L1, same aggregation."),
        "p5_et_hyperparams_L1": (hyperparams(cfg), "PAPER-SAFE. ET search space and the values chosen by the inner "
                                 "CV in the 125 L1 outer-fold fits (5 sectors × 5 seeds × 5 folds). There is no single "
                                 "final hyperparameter set: each outer fold is tuned separately (nested CV)."),
        "p5_dataset": (dataset(cfg), "PAPER-SAFE. Published preprocessed files (Mendeley Data V2). The target averages "
                       "rows i … i+143 of the file; the last three columns (Phase 0 audit) show how far that row window "
                       "drifts from 24 h of clock time."),
    }
    md = ["# Phase 5 evidence tables (P-00), generated by `src/evaluation/paper_evidence.py`\n",
          "Source: Phase 4 task records (tag `v1.1-trackR`) and the Phase 0 audit. Nothing was re-run. "
          f"F0 inputs: {', '.join(feature_sets(cfg)['F0'])}. F1 = F0 + {len(feature_sets(cfg)['F1']) - len(feature_sets(cfg)['F0'])} "
          "past-only engineered features.\n"]
    for k, (df, cap) in out.items():
        df.to_csv(T / f"{k}.csv", index=False)
        md += [f"## {k}\n", cap + "\n", df_to_markdown(df), ""]
    (T / "p5_evidence_tables.md").write_text("\n".join(md), encoding="utf-8")
    print(f"written: {len(out)} tables + p5_evidence_tables.md in {T}")


if __name__ == "__main__":
    main()
