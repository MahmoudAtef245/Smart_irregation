"""Reviewer requests after step 7.2 (2026-12-12), from recorded results only (nothing is trained).

Descriptive tables requested after the step 7.2 results were read; they change no choice and no pre-registered
analysis (labelled "requested after results" in the write-up).

    python -m src.evaluation.phase7_review72 --config configs/phase7.yaml

Outputs (reports/tables/):
- phase7_D_kaggle_vs_phase4_tasks.csv   per task: D (step 7.2, Kaggle) vs Phase 4 L0 ET-level-F1 (laptop):
                                         same test rows, same tuned parameters, max |Δ prediction|
- phase7_D_kaggle_vs_phase4_metrics.csv per sector and Table 3 metric: mean over seeds 42–46 of Phase 4,
                                         of step 7.2, and the difference (step 7.2 − Phase 4)
- phase7_E_vs_paper.csv                 every Table 3 cell of E: mean ± SD, seed range, outcome with wins at
                                         2 d.p. and ties at 2 d.p. separated
- phase7_E_vs_A.csv                     cell by cell E − A over the 25 (seed, fold) pairs: mean difference and
                                         number of pairs where E is better
- phase7_3a_class_counts.csv            rows of each true agronomic class in each outer test fold (S2, S3, S4)
- phase7_ablation_win_tie_loss(.csv, _cells.csv)  Table 3 cells at 2 d.p.: win / tie / loss, plus unrounded better
- phase7_3a_rare_class_training.csv     S4 Saturation / S3 Stress: rows in the training folds, training extreme,
                                         threshold, E's prediction extreme on that test fold
- phase7_review72.md                    the same tables in Markdown
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase4_tables import load_level
from src.evaluation.phase7_analysis import HIGHER, TABLE3, load_records7
from src.evaluation.phase7_analysis73 import CLASS_NAMES, classes_of, full_records
from src.models.phase4 import read_tasks
from src.models.phase7 import spec_of
from src.utils import PROJECT_ROOT, load_config

TOL = 1e-12
A_NOTE = ("A = the paper's architecture (XGBoost, monotone on water, the paper's F0 inputs) **tuned with our search space** (Phase 4 zoo, 30 Optuna trials, nested CV); it is not the authors' unpublished hyperparameters. "
          "The untuned reproduction with XGBoost defaults is R.")


def d_vs_phase4(cfg: dict, recs: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """D (Kaggle, step 7.2) against the Phase 4 L0 ET-level-F1 records (laptop)."""
    a, t, f = cfg["phase7"]["configs"]["D"]["phase4_record"]
    pdir = PROJECT_ROOT / "data" / "interim" / "phase4" / "L0" / "pred"
    p4 = read_tasks(cfg, "L0")
    p4 = p4[(p4["algo"] == a) & (p4["target"] == t) & (p4["fs"] == f)]
    rows = []
    for r in recs:
        if r["config"] != "D":
            continue
        q = np.load(pdir / f"{a}__{t}__{f}__s{r['sector']}__seed{r['seed']}__fold{r['fold']}.npz")
        same = np.array_equal(np.asarray(q["te"], dtype=int), np.asarray(r["te"], dtype=int))
        prow = p4[(p4["sector"] == r["sector"]) & (p4["seed"] == r["seed"]) & (p4["fold"] == r["fold"])]
        par = prow["params"].iloc[0] if "params" in prow and len(prow) else None
        rows.append({"sector": r["sector"], "seed": r["seed"], "fold": r["fold"], "same test rows": same,
                     "same tuned parameters": (par == r["params"]) if par is not None else None,
                     "max |Δp| (% VWC)": float(np.max(np.abs(q["p"] - np.asarray(r["p"])))) if same else np.nan})
    tasks = pd.DataFrame(rows).sort_values(["sector", "seed", "fold"])
    tasks["identical"] = tasks["max |Δp| (% VWC)"] <= TOL
    lv = load_level(cfg, "L0")
    ph4 = lv[(lv["algo"] == a) & (lv["target"] == t) & (lv["fs"] == f) & lv["seed"].isin(cfg["phase7"]["seeds"])]
    k72 = load_records7(PROJECT_ROOT / cfg["phase7"]["out_dir"] / "L0" / "tasks.jsonl")
    k72 = k72[k72["config"] == "D"].groupby(["sector", "seed"])[TABLE3].mean().reset_index()
    mrows = []
    for s in cfg["sectors"]:
        for m in TABLE3:
            x4 = ph4[ph4["sector"] == s][m].mean()
            x7 = k72[k72["sector"] == s][m].mean()
            mrows.append({"sector": s, "metric": m, "Phase 4 (laptop)": x4, "step 7.2 (Kaggle)": x7,
                          "step 7.2 − Phase 4": x7 - x4,
                          "published (Table 3, p. 11)": cfg["paper_table3"][s][m]})
    return tasks, pd.DataFrame(mrows)


def e_vs_paper(cfg: dict) -> pd.DataFrame:
    """E's Table 3 cells from phase7_ablation_E_table3.csv, outcome split into win / tie at 2 d.p. / not better."""
    c = pd.read_csv(cfg["paths"]["tables_dir"] / "phase7_ablation_E_table3.csv")
    c = c[c["metric"].isin(TABLE3)].copy()

    def cls(o: str) -> str:
        if o.startswith("better") and "equal" in o:
            return "better, but equal at 2 d.p. (tie at the paper's precision)"
        if o.startswith("better"):
            return "WIN (better at 2 d.p.)"
        if "equal" in o:
            return "not better, equal at 2 d.p. (tie at the paper's precision)"
        return "NOT better"
    c["outcome (wins and ties separated)"] = c["outcome"].map(cls)
    keep = ["sector", "metric", "published (Table 3, p. 11)", [x for x in c.columns if x.startswith("E =")][0],
            "seed range", "− published", "outcome (wins and ties separated)"]
    return c[keep]


def e_vs_a(cfg: dict, recs: list[dict]) -> pd.DataFrame:
    """E − A per cell over the 25 (seed, fold) pairs (same data, outer folds and seeds)."""
    df = pd.DataFrame([{"config": r["config"], "sector": r["sector"], "seed": r["seed"], "fold": r["fold"],
                        **{m: r[m] for m in TABLE3}} for r in recs if r["config"] in ("A", "E")])
    e = df[df["config"] == "E"].set_index(["sector", "seed", "fold"])
    a = df[df["config"] == "A"].set_index(["sector", "seed", "fold"])
    rows = []
    for s in cfg["sectors"]:
        for m in TABLE3:
            d = (e.loc[s][m] - a.loc[s][m]).dropna()
            better = (d > 0) if HIGHER[m] else (d < 0)
            rows.append({"sector": s, "metric": m, "E mean": e.loc[s][m].mean(),
                         "A mean (paper architecture, our search space)": a.loc[s][m].mean(),
                         "E − A (mean over pairs)": d.mean(), "pairs": len(d),
                         "E better in pairs": f"{int(better.sum())}/{len(d)}",
                         "equal": int((d == 0).sum())})
    return pd.DataFrame(rows)


def class_counts(cfg: dict, recs: list[dict], sectors: list[int]) -> pd.DataFrame:
    """True class counts in every outer test fold (from configuration A's records; folds are the same for all)."""
    rows = []
    for r in recs:
        if r["config"] != "A" or r["sector"] not in sectors:
            continue
        ct, _ = classes_of(cfg, r)
        row = {"sector": r["sector"], "seed": r["seed"], "fold": r["fold"], "test rows": len(ct)}
        row |= {CLASS_NAMES[k]: int((ct == k).sum()) for k in range(5)}
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["sector", "seed", "fold"])


def win_tie_loss(cfg: dict, configs: list[str], prefix: str = "phase7_ablation") -> pd.DataFrame:
    """Reviewer rule (2026-12-12) for every Table 3 comparison: each cell classified at the paper's two-decimal
    precision (mean rounded to 2 d.p. vs the printed value) as win / tie / loss, with the unrounded "better" count
    (strict comparison of the unrounded mean) beside it. Cells from ``<prefix>_<c>_table3.csv``, unrounded means from
    ``<prefix>_metrics.csv``."""
    rows, cells = [], []
    td = cfg["paths"]["tables_dir"]
    for c in configs:
        t = pd.read_csv(td / f"{prefix}_{c}_table3.csv")
        t = t[t["metric"].isin(TABLE3)]
        mt = pd.read_csv(td / f"{prefix}_metrics.csv")           # unrounded seed means (not the 3-d.p. strings)
        w = ti = lo = bet = 0
        for _, r in t.iterrows():
            mean = float(mt[(mt["config"] == c) & (mt["sector"] == r["sector"]) & (mt["metric"] == r["metric"])]["mean"].iloc[0])
            pub = float(r["published (Table 3, p. 11)"])
            hi = HIGHER[r["metric"]]
            rd = round(mean, 2)
            cls = "tie" if rd == round(pub, 2) else ("win" if (rd > pub if hi else rd < pub) else "loss")
            better = mean > pub if hi else mean < pub
            w += cls == "win"
            ti += cls == "tie"
            lo += cls == "loss"
            bet += better
            cells.append({"config": c, "sector": r["sector"], "metric": r["metric"], "mean": mean,
                          "mean at 2 d.p.": rd, "published": pub, "at 2 d.p.": cls, "unrounded better": better})
        rows.append({"config": c, "wins (2 d.p.)": w, "ties (2 d.p.)": ti, "losses (2 d.p.)": lo,
                     "better, unrounded": bet, "cells": len(t)})
    return pd.DataFrame(rows), pd.DataFrame(cells)


def rare_class_check(cfg: dict, recs: list[dict], configs: tuple[str, ...] = ("A", "B", "C", "D", "E", "F")) -> pd.DataFrame:
    """Per seed, the outer fold that holds the S4 Saturation block and the one that holds the S3 Stress block:
    rows of that class in the training folds, the training max (S4) / min (S3) of the target and the class threshold;
    then, for every configuration, its prediction extreme on that test fold and the rows it predicts in the class
    (from its record). Extra Trees predictions are averages of training targets, so they cannot leave the training
    range; XGBoost predictions are sums of tree outputs and can, in principle, so they are checked, not assumed."""
    from src.features.trackm import agronomic_class
    from src.models.phase4 import outer_folds
    from src.models.phase7 import get_data
    cases = [(4, 4, "Saturation", "SP", "max"), (3, 1, "Stress", "MADP", "min")]
    by = {(r["config"], r["sector"], r["seed"], r["fold"]): r for r in recs}
    rows = []
    for s, k, name, thr, ext in cases:
        th = cfg["thresholds"][s]
        for seed in cfg["phase7"]["seeds"]:
            for c in configs:
                data = get_data(cfg, s, spec_of(cfg, c)["fs"])
                y = np.asarray(data["y"], dtype=float)
                cl = agronomic_class(y, th)
                for fold, (tr, te) in enumerate(outer_folds(cfg, data, seed, False)):
                    if not (cl[te] == k).any():
                        continue
                    r = by[(c, s, seed, fold)]
                    assert r["te"] == [int(i) for i in te]
                    pe = np.asarray(r["p"], dtype=float)
                    ytr = float(y[tr].max() if ext == "max" else y[tr].min())
                    pex = float(pe.max() if ext == "max" else pe.min())
                    rows.append({"sector": s, "class": name, "seed": seed, "fold": fold, "config": c,
                                 "algorithm": spec_of(cfg, c)["algo"], "features": spec_of(cfg, c)["fs"],
                                 "class rows in test fold": int((cl[te] == k).sum()),
                                 "class rows in training folds": int((cl[tr] == k).sum()),
                                 f"training {ext} of target (% VWC)": ytr,
                                 "class threshold": f"{name} {'≥' if ext == 'max' else '<'} {thr} = {th[thr]}",
                                 f"prediction {ext} on this test fold": pex,
                                 "prediction outside training range": bool(pex > ytr if ext == "max" else pex < ytr),
                                 "rows predicted in the class": int((agronomic_class(pe, th) == k).sum()),
                                 "of which truly in the class": int(((agronomic_class(pe, th) == k) & (cl[te] == k)).sum())})
    return pd.DataFrame(rows)


def rare_class_summary(rc: pd.DataFrame) -> str:
    """Conclusion worded from the numbers of ``rare_class_check``."""
    out = []
    for (s, name), g in rc.groupby(["sector", "class"]):
        ext = "max" if name == "Saturation" else "min"
        tr = int(g["class rows in training folds"].max())
        lines = [f"**S{s} {name}:** the training folds hold {tr} rows of the class in every seed "
                 f"(training {ext} {g[f'training {ext} of target (% VWC)'].iloc[0]:.2f} % VWC; {g['class threshold'].iloc[0]})."]
        for c, h in g.groupby("config"):
            n_out = int(h["prediction outside training range"].sum())
            n_pred = int(h["rows predicted in the class"].sum())
            n_true = int(h["of which truly in the class"].sum())
            lines.append(f"{c} ({h['algorithm'].iloc[0]}): prediction {ext} {h[f'prediction {ext} on this test fold'].min():.2f}"
                         f"–{h[f'prediction {ext} on this test fold'].max():.2f}; outside the training range in {n_out}/{len(h)} seeds; "
                         f"{n_pred} rows predicted in the class, {n_true} correct.")
        out.append("  \n".join(lines))
    tot_true = int(rc["of which truly in the class"].sum())
    et = rc[rc["algorithm"].str.startswith("et")]
    xgb = rc[~rc["algorithm"].str.startswith("et")]
    concl = (f"**Conclusion.** No configuration predicts a single true row of these blocks ({tot_true} correct). "
             f"The Extra Trees configurations never leave the training range ({int(et['prediction outside training range'].sum())} "
             "cases), as expected, since their predictions are averages of training targets. The XGBoost configurations "
             f"leave it in {int(xgb['prediction outside training range'].sum())} of {len(xgb)} (configuration, seed) cases and "
             f"then predict {int(xgb['rows predicted in the class'].sum())} rows in the class, all wrong. With no training row "
             "of the class, the models do not learn where the class is; the missed block is a data limitation, "
             "consistent with the class shares below.")
    return "\n\n".join(out) + "\n\n" + concl


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    a = ap.parse_args(argv)
    cfg = load_config(PROJECT_ROOT / a.config)
    td = cfg["paths"]["tables_dir"]
    recs = full_records(PROJECT_ROOT / cfg["phase7"]["out_dir"] / "L0" / "tasks.jsonl", ["A", "B", "C", "D", "E", "F"])
    tasks, met = d_vs_phase4(cfg, recs)
    ep, ea, cc = e_vs_paper(cfg), e_vs_a(cfg, recs), class_counts(cfg, recs, [2, 3, 4])
    tasks.to_csv(td / "phase7_D_kaggle_vs_phase4_tasks.csv", index=False)
    met.to_csv(td / "phase7_D_kaggle_vs_phase4_metrics.csv", index=False)
    ep.to_csv(td / "phase7_E_vs_paper.csv", index=False)
    ea.to_csv(td / "phase7_E_vs_A.csv", index=False)
    cc.to_csv(td / "phase7_3a_class_counts.csv", index=False)
    rng = cc.groupby("sector")[list(CLASS_NAMES.values()) + ["test rows"]].agg(["min", "max"])
    rng.columns = [f"{c} {s}" for c, s in rng.columns]
    summ = tasks.groupby("sector").agg(tasks=("identical", "size"), identical=("identical", "sum"),
                                       same_params=("same tuned parameters", "sum"),
                                       max_abs_dp=("max |Δp| (% VWC)", "max")).reset_index()
    md = ("# Reviewer requests after step 7.2 (requested after results; descriptive only)\n\n"
          "## 6. D: step 7.2 (Kaggle) vs Phase 4 L0 ET-level-F1 (laptop)\n\n" + df_to_markdown(summ) +
          f"\n\nOverall: {int(tasks['identical'].sum())}/{len(tasks)} tasks identical; max |Δp| = "
          f"{tasks['max |Δp| (% VWC)'].max():.4f} % VWC.\n\n" + df_to_markdown(met.round(4)) +
          "\n\n## a. E against the paper, every Table 3 cell\n\n" + df_to_markdown(ep) +
          "\n\n## b. E vs A, cell by cell over 25 (seed, fold) pairs\n\n" + df_to_markdown(ea.round(4)) +
          "\n\n## c. True class rows per outer test fold (S2, S3, S4; min and max over 5 seeds × 5 folds)\n\n" +
          df_to_markdown(rng.reset_index()) + "\n\nEvery fold: `phase7_3a_class_counts.csv`.\n")
    wtl, wtl_cells = win_tie_loss(cfg, ["A", "B", "C", "D", "E", "F"])
    wtl.to_csv(td / "phase7_ablation_win_tie_loss.csv", index=False)
    wtl_cells.to_csv(td / "phase7_ablation_win_tie_loss_cells.csv", index=False)
    rc = rare_class_check(cfg, recs)
    rc.to_csv(td / "phase7_3a_rare_class_training.csv", index=False)
    shares = pd.read_csv(td / "00_class_distribution_vs_paper.csv")
    sh = shares[shares["sector"].isin([3, 4]) & shares["source"].isin(["dataset (all rows)", "paper Fig. 5 (p. 10)"])]
    md += ("\n## Table 3 cells at the paper's precision (reviewer rule 2026-12-12)\n\n"
           "Each cell: mean rounded to 2 d.p. vs the printed value → win / tie / loss; \"better, unrounded\" = the "
           "strict comparison of the unrounded mean (the earlier count).\n\n" + df_to_markdown(wtl) +
           "\n\nPer cell: `phase7_ablation_win_tie_loss_cells.csv`.\n"
           "\n## Rare classes: are they in the training folds? (S4 Saturation, S3 Stress)\n\n" + df_to_markdown(rc.round(3)) +
           "\n\n" + rare_class_summary(rc) +
           "\n\nClass shares of the target (`00_class_distribution_vs_paper.csv`, %; S4 paper values read with "
           "the swap of P7-D22: Excess 5.0, Saturation 4.9):\n\n" +
           df_to_markdown(sh[["sector", "source", "Stress", "Saturation"]]) + "\n")
    md = md.replace("## b. E vs A, cell by cell over 25 (seed, fold) pairs\n\n",
                    "## b. E vs A, cell by cell over 25 (seed, fold) pairs\n\n" + A_NOTE + "\n\n")
    (td / "phase7_review72.md").write_text(md, encoding="utf-8")
    print(wtl.to_string())
    print(rc.to_string())
    print(summ.to_string())
    print(met.round(4).to_string())
    print(ep.to_string())
    print(ea.round(4).to_string())
    print(rng.to_string())


if __name__ == "__main__":
    main()
