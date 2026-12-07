"""Checkpoint 2.5: combined A + B + C comparison, the R-25 roles, the R-24 replacement rule, the Phase 3 list.

Rules (DECISIONS D-27, D-28), fixed before Stage C:
    ranking      = selection score (R-13), tie-break = sectors with skill > 0; superseded rows (bug B-01) excluded
    incumbents   = best Stage A/B configuration per role; references (persistence, Adamo reproduction) are not
                   candidates for the four model roles
    replacement  = the best Stage C qualifier replaces the incumbent only if its score >= incumbent + 0.01
    roles        = overall winner (eligible: score > 0), best MILP-embeddable (MILP "yes"), best deployable
                   (F2 / F2+EC), best decision-usable (passes the D-27 water check), best Adamo (R-18)
Validation only: nothing here reads test rows.

Usage:
    python -m src.models.phase2_final --config configs/phase2.yaml
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.models.phase2 import FS_NAME, bar_figure, comparison, fmt, heatmap_figure
from src.utils import load_config

K4 = ["model", "target_type", "feature_set", "variant"]
REFERENCES = {"persistence", "adamo_repro"}
FS_BACK = {"F0_wt": "F0", "F1_wt": "F1", "F0_h": "F0"}
ALGO_BACK = {"hybrid_wt": "hybrid", "hybrid_v2": "hybrid", "mlp_ts": "mlp"}


def combined(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A + B + C summary with water check, notes and superseded flags; ranks only the non-superseded rows."""
    from src.models.phase2 import stage_rows
    summ, sec = comparison(cfg, ["A", "B", "C"])
    wc = pd.read_csv(cfg["paths"]["tables_dir"] / "phase2_water_check.csv")
    wc["feature_set"] = wc["feature_set"].map(FS_NAME)
    summ = summ.merge(wc.drop(columns=["stage"]), on=K4, how="left")
    sup = cfg["superseded"]
    summ["water_check"] = np.where(summ["model"].isin(list(sup)), "not checked (superseded)",
                                   summ["water_check"].fillna("not checked"))
    rows = stage_rows(cfg, ["C"])
    notes = rows.groupby(["model", "target_type", "feature_set", "variant"])["note"].first().reset_index() \
        if "note" in rows else pd.DataFrame(columns=K4 + ["note"])
    notes["feature_set"] = notes["feature_set"].map(FS_NAME)
    summ = summ.merge(notes, on=K4, how="left")
    summ["note"] = np.where(summ["model"].isin(list(sup)), summ["model"].map(sup), summ["note"].fillna(""))
    summ["superseded"] = summ["model"].isin(list(sup))
    live = summ[~summ["superseded"]].sort_values(["selection_score", "n_sectors_skill_gt0"], ascending=False)
    dead = summ[summ["superseded"]]
    summ = pd.concat([live, dead], ignore_index=True)
    summ["rank"] = [i + 1 if not s else np.nan for i, s in enumerate(summ["superseded"])]
    return summ, sec


def _best(d: pd.DataFrame) -> pd.Series | None:
    d = d.sort_values(["selection_score", "n_sectors_skill_gt0"], ascending=False)
    return d.iloc[0] if len(d) else None


def roles(cfg: dict, summ: pd.DataFrame) -> pd.DataFrame:
    """Apply D-28: incumbents from A + B, replacement by Stage C only with a margin of >= 0.01."""
    margin = cfg["stage_C"]["replacement_margin"]
    cand = summ[~summ["superseded"] & ~summ["model"].isin(REFERENCES)]
    qual = {
        "overall winner": cand["selection_score"] > 0,
        "best MILP-embeddable": cand["milp_embeddable"] == "yes",
        "best deployable": cand["feature_set"].isin(["F2", "F2+EC"]),
        "best decision-usable": cand["water_check"] == "pass",
    }
    out = []
    for role, mask in qual.items():
        q = cand[mask]
        inc, ch = _best(q[q["stage"].isin(["A", "B"])]), _best(q[q["stage"] == "C"])
        out.append(_decide(role, inc, ch, margin))
    ad = summ[((summ["model"] == "adamo_repro") & (summ["feature_set"] == "F0")) |
              ((summ["model"] == "xgb_mono") & (summ["target_type"] == "level") & (summ["feature_set"] == "F0")
               & (summ["variant"] == "A_per_sector"))]
    adc = summ[(summ["model"] == "xgb_mono") & (summ["target_type"] == "level") & (summ["feature_set"] == "F0_wt")]
    out.append(_decide("best Adamo (R-18)", _best(ad), _best(adc), margin))
    t = pd.DataFrame(out)
    for col, lab in (("selected", "selected"),):
        lab_ = []
        for r in t.itertuples():
            row = summ[summ["configuration"] == r.selected].iloc[0] if isinstance(r.selected, str) else None
            note = ""
            if row is not None and r.role == "best decision-usable" and row["selection_score"] <= 0:
                note = "not better than persistence (R-25: taken to Phase 3 as the most accurate decision-usable model)"
            if row is not None and r.role != "best Adamo (R-18)" and row["selection_score"] <= 0 and not note:
                note = "score <= 0: not eligible as a winner (R-13)"
            lab_.append(note)
        t["label"] = lab_
    return t


def _decide(role: str, inc: pd.Series | None, ch: pd.Series | None, margin: float) -> dict:
    rec = {"role": role,
           "incumbent_A_B": inc["configuration"] if inc is not None else "none",
           "incumbent_score": float(inc["selection_score"]) if inc is not None else np.nan,
           "best_stage_C": ch["configuration"] if ch is not None else "none",
           "stage_C_score": float(ch["selection_score"]) if ch is not None else np.nan}
    if inc is None and ch is None:
        rec |= {"selected": "none", "decision": "no qualifying configuration"}
    elif inc is None:
        rec |= {"selected": ch["configuration"], "decision": "no A/B incumbent: best Stage C qualifier"}
    elif ch is None:
        rec |= {"selected": inc["configuration"], "decision": "no Stage C qualifier: incumbent kept"}
    else:
        diff = float(ch["selection_score"] - inc["selection_score"])
        if diff >= margin - 1e-12:
            rec |= {"selected": ch["configuration"], "decision": f"replaced: Stage C higher by {diff:+.3f} (>= {margin})"}
        else:
            rec |= {"selected": inc["configuration"], "decision": f"kept: Stage C differs by {diff:+.3f} (< +{margin})"}
    return rec


def stage_c_table(summ: pd.DataFrame) -> pd.DataFrame:
    """Every Stage C configuration next to its Stage A/B counterpart (same algorithm family, F0/F1 water total)."""
    idx = summ[summ["stage"].isin(["A", "B"])].set_index(K4)          # counterparts come from Stages A / B
    rows = []
    for r in summ[summ["stage"] == "C"].itertuples():
        ca, cf = ALGO_BACK.get(r.model, r.model), FS_BACK.get(r.feature_set, r.feature_set)
        key = (ca, r.target_type, cf, r.variant)
        if key not in idx.index:
            key = (ca, r.target_type, "F0", r.variant)
        cp = idx.loc[key] if key in idx.index else None
        rows.append({"configuration": r.configuration, "label": r.note, "score": round(r.selection_score, 3),
                     "score_std": round(r.score_std, 3), "sectors_gt0": r.n_sectors_skill_gt0,
                     "mean_MAE": round(r.mean_MAE_all_sectors, 3),
                     **{f"MAE_s{s}": getattr(r, f"MAE_s{s}") for s in range(1, 6)},
                     "water_check": r.water_check, "water_by_sector": r.by_sector,
                     "counterpart": " | ".join(map(str, key)) if cp is not None else "none",
                     "counterpart_score": round(float(cp["selection_score"]), 3) if cp is not None else np.nan,
                     "change_vs_counterpart": round(r.selection_score - float(cp["selection_score"]), 3)
                     if cp is not None else np.nan})
    return pd.DataFrame(rows).sort_values("score", ascending=False)


def phase3_list(summ: pd.DataFrame, rl: pd.DataFrame) -> pd.DataFrame:
    sel = {}
    for r in rl.itertuples():
        if r.selected != "none":
            sel.setdefault(r.selected, []).append(r.role + (f" [{r.label}]" if r.label else ""))
    sel.setdefault("persistence | level | F0 | per-sector", []).append("naive baseline (persistence)")
    sel.setdefault("adamo_repro | level | F0 | per-sector", []).append("Adamo reproduction (reference, R-28)")
    rows = []
    for conf, rs in sel.items():
        x = summ[summ["configuration"] == conf].iloc[0]
        rows.append({"configuration": conf, "roles": "; ".join(rs), "stage": x["stage"],
                     "selection_score": round(float(x["selection_score"]), 3), "sectors_gt0": int(x["n_sectors_skill_gt0"]),
                     "mean_MAE_val": round(float(x["mean_MAE_all_sectors"]), 3), "milp_embeddable": x["milp_embeddable"],
                     "deployable": "yes (moisture reading only)" if x["model"] == "persistence" else x["deployable"],
                     "water_check": x["water_check"],
                     "phase3_runs": "no new run: Phase 1 test numbers reused (R-28; test_log phase1_adamo)"
                     if x["model"] == "adamo_repro"
                     else "in-season test + dry-down test, once each"})
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    P = cfg["paths"]
    summ, sec = combined(cfg)
    sec.to_csv(P["tables_dir"] / "phase2_stageABC_sector_metrics.csv", index=False)
    d = fmt(summ, ["water_check", "by_sector", "note"])
    d.to_csv(P["tables_dir"] / "phase2_comparison_ABC.csv", index=False)
    md = ["# Phase 2 comparison after Stage C (Stages A + B + C; validation only)\n",
          "Selection score (R-13) = unweighted mean over sectors of 1 − MAE / MAE persistence on validation; "
          "± = seed std; MAE in % VWC. Water check (R-25, D-27): pass = no failed (sector, water input) pair and "
          "at least one pass; pairs without a significant measured effect are 'cannot be checked'. Superseded "
          "rows (bug B-01) are listed last, unranked. Pooled rows: R-12 exclusion.\n",
          df_to_markdown(d.drop(columns=["by_sector"])), ""]
    (P["tables_dir"] / "phase2_comparison_ABC.md").write_text("\n".join(md), encoding="utf-8")
    c = stage_c_table(summ)
    c.to_csv(P["tables_dir"] / "phase2_stageC.csv", index=False)
    (P["tables_dir"] / "phase2_stageC.md").write_text(
        "# Stage C results (R-24; run list D-26; validation only)\n\n"
        "Counterpart = the same algorithm and target with the 24-h water total (F0/F1) or, for the new MLP and "
        "hybrids, the Phase-2 version. change = Stage C score − counterpart score.\n\n" + df_to_markdown(c) + "\n",
        encoding="utf-8")
    rl = roles(cfg, summ)
    rl.to_csv(P["tables_dir"] / "phase2_roles.csv", index=False)
    p3 = phase3_list(summ, rl)
    p3.to_csv(P["tables_dir"] / "phase2_phase3_list.csv", index=False)
    (P["tables_dir"] / "phase2_phase3_list.md").write_text(
        "# Checkpoint 2.5: roles after the replacement rule, and the Phase 3 list (D-28)\n\n"
        "## Roles\n\n" + df_to_markdown(rl) + "\n\n## Models for Phase 3\n\n" + df_to_markdown(p3) + "\n",
        encoding="utf-8")
    live = summ[~summ["superseded"]].copy()
    bar_figure(cfg, live, "phase2_ABC_score_bar", "Phase 2 after Stage C: selection score on validation, all configurations")
    heatmap_figure(cfg, live, sec, "phase2_ABC_heatmap",
                   "Phase 2 after Stage C: validation MAE (% VWC, numbers) and skill vs persistence (colour)")
    pd.set_option("display.width", 250)
    print(c.drop(columns=["water_by_sector"]).to_string())
    print(rl.to_string())
    print(p3.to_string())


if __name__ == "__main__":
    main()
