"""Coefficients of the tuned linear Δ models (lasso, ridge) per sector and feature set.

Refits each cached configuration on its training split (seed 42, same params as Phase 2) and
writes the standardised coefficients (per 1 std of the input; % VWC of Δ) and the intercept.
Shows which inputs a Δ model actually uses (an all-zero lasso = persistence + constant drift).

Usage:
    python -m src.evaluation.inspect_linear --config configs/phase2.yaml
"""
from __future__ import annotations

import argparse

import joblib
import numpy as np
import pandas as pd

from src.data.load import feature_sets
from src.models.phase2 import FS_NAME, assignments, sector_data
from src.models.zoo import Candidate
from src.utils import load_config


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    asg = assignments(cfg)
    rows = []
    for algo in ("lasso", "ridge"):
        for fs, stage in (("F0", "A"), ("F1", "B"), ("F2_eng", "B"), ("F2+EC_eng", "B")):
            feats = feature_sets(cfg)[fs]
            for s in cfg["sectors"]:
                p = cfg["paths"]["interim_dir"] / "phase2" / stage / f"{algo}__delta__{fs}__A_per_sector__s{s}.pkl"
                if not p.exists():
                    continue
                params = joblib.load(p)["params"]
                d = sector_data(cfg, s, feats, asg)
                c = Candidate(algo, "delta", params, feats, seed=cfg["seed"])
                c.fit(d["Xraw"].iloc[d["tr"]], d["Xff"].iloc[d["tr"]], d["y"][d["tr"]])
                coef = c.model[-1].coef_
                nz = [(f, float(v)) for f, v in zip(feats, coef) if abs(v) > 1e-9]
                nz.sort(key=lambda x: -abs(x[1]))
                rows.append({"model": algo, "feature_set": FS_NAME[fs], "sector": s, "params": params,
                             "intercept": float(c.model[-1].intercept_), "n_nonzero": len(nz),
                             "n_features": len(feats),
                             "coef_water_vol_to_24h": float(dict(zip(feats, coef))["water_vol_to_24h"]),
                             "top_coefficients": "; ".join(f"{f} {v:+.3f}" for f, v in nz[:5])})
    t = pd.DataFrame(rows)
    t.to_csv(cfg["paths"]["tables_dir"] / "phase2_linear_coefficients.csv", index=False)
    print(t.drop(columns=["params"]).to_string())


if __name__ == "__main__":
    main()
