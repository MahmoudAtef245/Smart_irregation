"""Step 7.3 analysis (phase7_analysis73): synthetic records with a known answer."""
import copy
import json

import numpy as np
import pandas as pd
import pytest

from src.evaluation import phase7_analysis73 as p73
from src.evaluation.metrics import regression_and_class_metrics
from src.models import phase4
from src.models.phase7 import get_data
from src.utils import load_config


def _cfg(tmp_path):
    cfg = copy.deepcopy(load_config("configs/phase7.yaml"))
    cfg["paths"]["tables_dir"] = tmp_path
    cfg["phase7"]["seeds"] = [42]
    return cfg


def _write(path, cfg, configs, pred):
    with open(path, "w", encoding="utf-8") as fh:
        for c in configs:
            for s in cfg["sectors"]:
                data = get_data(cfg, s, "F1")
                for k, (tr, te) in enumerate(phase4.outer_folds(cfg, data, 42, False)):
                    y = data["y"][te]
                    p = pred(y)
                    met = regression_and_class_metrics(y, p, cfg["thresholds"][s])
                    r = {"key": f"{c}__s{s}__seed42__fold{k}", "config": c, "sector": s, "seed": 42, "fold": k,
                         "te": [int(i) for i in te], "p": [float(v) for v in p]} | met
                    fh.write(json.dumps(r) + "\n")


def test_3a_perfect_predictions_give_f1_one(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    monkeypatch.setattr(p73, "AUDIT_CONFIGS", ["A"])
    rec = tmp_path / "tasks.jsonl"
    _write(rec, cfg, ["A"], lambda y: np.asarray(y, dtype=float))
    p73.audit_3a(cfg, rec)
    d = pd.read_csv(tmp_path / "phase7_3a_definitions.csv")
    for defn in ["primary", "pooled", "weighted"]:
        assert np.allclose(d[d["definition"] == defn]["F1 mean"], 1.0)
    # fixed5 counts absent classes as 0 -> <= primary
    m = d.pivot_table(index="sector", columns="definition", values="F1 mean")
    assert (m["fixed5"] <= m["primary"] + 1e-12).all()
    pc = pd.read_csv(tmp_path / "phase7_3a_per_class.csv")
    assert np.allclose(pc["share_of_shortfall"], 0.0)


def test_3a_refuses_a_record_whose_f1_does_not_match(tmp_path, monkeypatch):
    cfg = _cfg(tmp_path)
    monkeypatch.setattr(p73, "AUDIT_CONFIGS", ["A"])
    rec = tmp_path / "tasks.jsonl"
    _write(rec, cfg, ["A"], lambda y: np.asarray(y, dtype=float) + 3.0)
    lines = rec.read_text(encoding="utf-8").splitlines()
    r = json.loads(lines[0])
    r["F1_macro"] += 0.01
    rec.write_text("\n".join([json.dumps(r)] + lines[1:]) + "\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        p73.audit_3a(cfg, rec)


def test_paired_changes_known_difference(tmp_path):
    cfg = _cfg(tmp_path)
    rows = []
    for c, shift in (("E", 0.0), ("E-w", -0.2)):
        for s in cfg["sectors"]:
            for seed in [42, 43, 44, 45, 46]:
                v = 1.0 + 0.01 * seed + shift
                rows.append({"config": c, "sector": s, "seed": seed, "MAE": v, "RMSE": v, "R2": 0.9,
                             "F1_macro": 0.9 - shift, "Accuracy": 0.9, "max_abs_err": 1.0, "bias": 0.0})
    ch = p73.paired_changes(cfg, pd.DataFrame(rows), [("w", "E-w", "E")])
    mae = ch[(ch["metric"] == "MAE") & (ch["sector"] != "mean over sectors")]
    assert np.allclose(mae["mean_diff"], -0.2) and (mae["x better in seeds"] == "5/5").all()
    f1 = ch[(ch["metric"] == "F1_macro") & (ch["sector"] == "mean over sectors")]
    assert np.isclose(f1["mean_diff"].iloc[0], 0.2)
