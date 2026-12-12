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
from src.utils import PROJECT_ROOT, load_config

TOL = 1e-12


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
            rows.append({"sector": s, "metric": m, "E mean": e.loc[s][m].mean(), "A mean": a.loc[s][m].mean(),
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


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    a = ap.parse_args(argv)
    cfg = load_config(PROJECT_ROOT / a.config)
    td = cfg["paths"]["tables_dir"]
    recs = full_records(PROJECT_ROOT / cfg["phase7"]["out_dir"] / "L0" / "tasks.jsonl", ["A", "D", "E"])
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
    (td / "phase7_review72.md").write_text(md, encoding="utf-8")
    print(summ.to_string())
    print(met.round(4).to_string())
    print(ep.to_string())
    print(ea.round(4).to_string())
    print(rng.to_string())


if __name__ == "__main__":
    main()
