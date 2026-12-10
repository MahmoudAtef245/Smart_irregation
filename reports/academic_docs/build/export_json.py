"""Bundle the recorded numbers the two DOCX builders need into one JSON file (read-only on the research).

Sources: reports/tables/p9_*.csv (P-09, tag v1.1-trackR records), reports/tables/p5_dataset.csv,
reports/tables/00_preprocessed_column_ranges.csv, and reports/academic_docs/evidence/*.csv
(written by collect_evidence.py from data/interim/phase4/L0/tasks.jsonl).

Usage: .venv/Scripts/python.exe reports/academic_docs/build/export_json.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
T = ROOT / "reports" / "tables"
E = ROOT / "reports" / "academic_docs" / "evidence"


def _clean(x):
    """Replace NaN (not valid JSON) with None, recursively."""
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_clean(v) for v in x]
    if isinstance(x, float) and x != x:
        return None
    return x


def main() -> None:
    out: dict = {}
    out["cmp"] = pd.read_csv(E / "doc1_published_vs_et.csv").to_dict("records")
    out["extra"] = pd.read_csv(E / "et_l0_extra_metrics_by_sector.csv").to_dict("records")
    over = pd.read_csv(E / "et_l0_unweighted_mean_over_sectors.csv", index_col=0)
    out["overall"] = {c: over[c].to_dict() for c in over.columns}
    out["fold0"] = pd.read_csv(E / "et_seed42_fold0_hyperparams.csv").to_dict("records")
    out["fold_sizes"] = pd.read_csv(E / "et_l0_fold_sizes.csv").to_dict("records")
    out["hyper"] = pd.read_csv(T / "p9_et_hyperparams_l0.csv").to_dict("records")
    cs = pd.read_csv(T / "p9_class_shares.csv")
    out["class_shares"] = cs[cs.series.isin(["target", "ET-level-F1 (out-of-fold)"])].to_dict("records")
    sb = pd.read_csv(T / "p9_sensitivity_boxstats.csv")
    out["sens"] = sb[sb.model == "ET-level-F1"].drop(columns=["label"]).to_dict("records")
    sg = pd.read_csv(T / "p9_shap_global.csv")
    out["shap_global"] = sg[sg.model == "ET-level-F1"].drop(columns=["label"]).to_dict("records")
    sbs = pd.read_csv(T / "p9_shap_by_sector.csv")
    out["shap_by_sector"] = sbs[sbs.model == "ET-level-F1"].to_dict("records")
    ident = pd.read_csv(T / "p9_refit_identity.csv")
    out["identity_et_max"] = float(ident[ident.model == "ET-level-F1"].max_abs_diff_vs_recorded.max())
    out["identity_et_n"] = int((ident.model == "ET-level-F1").sum())
    add = pd.read_csv(T / "p9_shap_additivity.csv")
    out["additivity_et_max"] = float(add[add.model == "ET-level-F1"].max_abs_additivity_error.max())
    mdi = pd.read_csv(T / "p9_et_mdi.csv")
    out["mdi_mean_top"] = (mdi.groupby("feature").mdi.mean().sort_values(ascending=False).head(8)
                           .round(3).to_dict())
    out["dataset"] = pd.read_csv(T / "p5_dataset.csv").to_dict("records")
    rng = pd.read_csv(T / "00_preprocessed_column_ranges.csv")
    keep = ["soil_moisture", "target_mean_24h", "water_vol_to_24h", "water_vol_past_4h", "ec", "ph",
            "weather_temp", "weather_radiation"]
    out["ranges"] = rng[rng.column.isin(keep)][["sector", "column", "min", "median", "max", "mean", "std"]] \
        .to_dict("records")
    (ROOT / "reports" / "academic_docs" / "build" / "evidence.json").write_text(
        json.dumps(_clean(out), indent=1, ensure_ascii=False), encoding="utf-8")
    print("ok", {k: (len(v) if isinstance(v, list) else "") for k, v in out.items()})


if __name__ == "__main__":
    main()
