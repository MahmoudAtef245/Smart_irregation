"""Step 7.2 analysis (phase7_analysis.ablation): synthetic records with a known answer."""
import copy
import json

import numpy as np

from src.evaluation import phase7_analysis as pa
from src.utils import load_config


def _records(path, cfg):
    rng = np.random.default_rng(0)
    base = {s: rng.uniform(0.5, 2.0) for s in cfg["sectors"]}
    with open(path, "w", encoding="utf-8") as fh:
        for c in pa.ABLATION:
            for s in cfg["sectors"]:
                for seed in cfg["phase7"]["seeds"]:
                    for k in cfg["phase7"]["folds"]:
                        noise = rng.normal(0, 0.01)
                        mae = base[s] + noise - (0.1 if c == "B" else 0.0)       # B = A − 0.1 in every unit
                        if c == "A":
                            mae = base[s] + noise
                        r = {"key": f"{c}__s{s}__seed{seed}__fold{k}", "config": c, "kind": "tune", "algo": "x",
                             "target": "level", "fs": "F1", "weighted": False, "sector": s, "seed": seed, "fold": k,
                             "n_trials": 30, "time_s": 1.0, "MAE": mae, "RMSE": mae * 1.3, "R2": 0.9,
                             "F1_macro": 0.9, "Accuracy": 0.95, "max_abs_err": 5.0, "bias": 0.0,
                             "env": {"commit": "x", "python": "3"}}
                        fh.write(json.dumps(r) + "\n")
    return base


def test_ablation_decomposition_and_tables(tmp_path):
    cfg = copy.deepcopy(load_config("configs/phase7.yaml"))
    cfg["paths"]["tables_dir"] = tmp_path
    rec = tmp_path / "tasks.jsonl"
    _records(rec, cfg)
    pa.ablation(cfg, rec)
    for f in ["phase7_ablation_metrics.csv", "phase7_ablation_table3_counts.csv",
              "phase7_ablation_decomposition.csv", "phase7_ablation_table3.md"]:
        assert (tmp_path / f).exists()
    import pandas as pd
    d = pd.read_csv(tmp_path / "phase7_ablation_decomposition.csv")
    ba = d[(d["x"] == "B") & (d["y"] == "A") & (d["metric"] == "MAE")]
    per = ba[ba["sector"] != "mean over sectors"]
    assert len(per) == 5 and np.allclose(per["mean_diff"], -0.1, atol=0.02)
    assert (per["x better in seeds"] == "5/5").all()


def test_units_refuse_incomplete(tmp_path):
    cfg = copy.deepcopy(load_config("configs/phase7.yaml"))
    rec = tmp_path / "tasks.jsonl"
    _records(rec, cfg)
    lines = rec.read_text(encoding="utf-8").splitlines()
    rec.write_text("\n".join(lines[1:]) + "\n", encoding="utf-8")      # drop A s1 seed42 fold0
    import pytest
    with pytest.raises(SystemExit):
        pa.units7(cfg, pa.load_records7(rec), pa.ABLATION)
