"""Diagnostic: how sensitive are macro-F1 / accuracy to the definition? (explains the L0 gap to Table 3)

Reads the saved L0 out-of-fold predictions; trains nothing.
    python -m src.evaluation.f1_variants --config configs/phase1.yaml
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedGroupKFold

from src.data.audit import df_to_markdown
from src.data.split import block_groups
from src.features.trackm import agronomic_class
from src.utils import load_config


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="configs/phase1.yaml")
    cfg = load_config(ap.parse_args(argv).config)
    oof = pd.read_csv(cfg["paths"]["interim_dir"] / "phase1_oof_predictions.csv", parse_dates=["ts"])
    o = oof[oof["level"] == "L0"]
    recs = []
    for s, g in o.groupby("sector"):
        th = cfg["thresholds"][s]
        ct = agronomic_class(g["y"], th)
        groups = block_groups(g["ts"], cfg["cv"]["block_days"])
        vals: dict[str, list[float]] = {k: [] for k in ["macro_union", "macro_true_only", "weighted", "micro",
                                                        "fold_mean_macro_true_only", "accuracy"]}
        for seed in cfg["seeds"]:
            cp = agronomic_class(g[f"adamo_seed{seed}"], th)
            vals["macro_union"].append(f1_score(ct, cp, average="macro", labels=np.union1d(ct, cp), zero_division=0))
            vals["macro_true_only"].append(f1_score(ct, cp, average="macro", labels=np.unique(ct), zero_division=0))
            vals["weighted"].append(f1_score(ct, cp, average="weighted", zero_division=0))
            vals["micro"].append(f1_score(ct, cp, average="micro", zero_division=0))
            vals["accuracy"].append(accuracy_score(ct, cp))
            sgkf = StratifiedGroupKFold(n_splits=cfg["cv"]["n_splits"], shuffle=True, random_state=seed)
            fm = [f1_score(ct[te], cp[te], average="macro", labels=np.unique(ct[te]), zero_division=0)
                  for _, te in sgkf.split(g, ct, groups)]
            vals["fold_mean_macro_true_only"].append(float(np.mean(fm)))
        rec = {"sector": s, "paper_F1_macro": cfg["paper_table3"][s]["F1_macro"],
               "paper_Accuracy": cfg["paper_table3"][s]["Accuracy"]}
        rec |= {k: round(float(np.mean(v)), 3) for k, v in vals.items()}
        cls, cnt = np.unique(ct, return_counts=True)
        rec["class_counts (0=Danger..4=Sat)"] = ", ".join(f"{c}:{n}" for c, n in zip(cls, cnt))
        recs.append(rec)
    df = pd.DataFrame(recs)
    df.to_csv(cfg["paths"]["tables_dir"] / "phase1_f1_variants.csv", index=False)
    (cfg["paths"]["tables_dir"] / "phase1_f1_variants.md").write_text(
        "# L0 classification metrics under different F1 definitions (mean over 5 seeds)\n\n" + df_to_markdown(df) + "\n",
        encoding="utf-8")
    print(df.to_string())


if __name__ == "__main__":
    main()
