"""Phase 7 step 7.4: equal-weight ensemble ENS = 0.5 x B + 0.5 x E from recorded predictions (nothing is trained).

Written and committed before any step 7.4 result was read (P7-D23). Reuses the step 7.2/7.3 functions (seed-level
units, Table 3 comparison, win / tie / loss, paired changes) and the record metric code; edits nothing.

    python -m src.evaluation.phase7_ensemble74 --config configs/phase7.yaml

Steps:
1. For every (sector, seed 42-46, outer fold): read the B and E records, check they hold the same outer test rows,
   recompute B's and E's metrics from their recorded predictions with ``regression_and_class_metrics`` and check them
   against the records (tolerance 1e-9), then ENS = 0.5 x p_B + 0.5 x p_E and its metrics with the same function.
2. Seed-level units, Table 3 comparison, counts and win / tie / loss at 2 d.p. for ENS; seed-paired changes ENS - E
   and ENS - B.
3. Water check: the members' seed-42 refits of step 7.2 (exact, ``phase7_water_deltas.csv.gz``); the ensemble is
   linear in its members, so delta_ENS = 0.5 x delta_B + 0.5 x delta_E row by row. Pass = no negative delta.
4. Candidate rule (P7-D23): ENS replaces E only if (1) lower mean sector MAE than E, (2) no more Table 3 losses at
   2 d.p. than E, (3) passes the water check.
Outputs (reports/tables): phase7_74_metrics.csv, phase7_74_ENS_table3.csv, phase7_74_table3_counts.csv,
phase7_74_win_tie_loss(_cells).csv, phase7_74_changes.csv, phase7_74_member_check.csv, phase7_74_water_boxstats.csv,
phase7_74_candidate.csv, phase7_74.md.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.metrics import regression_and_class_metrics
from src.evaluation.phase4_tables import load_level
from src.evaluation.phase7_analysis import ALL_METRICS, TABLE3, metric_table, table3, units7
from src.evaluation.phase7_analysis73 import full_records, paired_changes
from src.models.phase4 import REPRO
from src.models.phase7 import get_data, spec_of
from src.utils import PROJECT_ROOT, load_config

MEMBERS = ("B", "E")          # P7-D23: best monotone XGB and best monotone ET by mean sector MAE
CANDIDATE = "E"
METRIC_TOL = 1e-9


def ensemble_units(cfg: dict, recs: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-fold metric rows of ENS (and the member re-computation check)."""
    by = {(r["config"], r["sector"], r["seed"], r["fold"]): r for r in recs}
    rows, chk = [], []
    fs = {spec_of(cfg, c)["fs"] for c in MEMBERS}
    if len(fs) != 1:
        raise SystemExit(f"members use different feature sets {fs}")
    (feat_set,) = fs
    for s in cfg["sectors"]:
        y = get_data(cfg, s, feat_set)["y"]
        th = cfg["thresholds"][s]
        for seed in cfg["phase7"]["seeds"]:
            for k in cfg["phase7"]["folds"]:
                rb, re_ = by.get((MEMBERS[0], s, seed, k)), by.get((MEMBERS[1], s, seed, k))
                if rb is None or re_ is None:
                    raise SystemExit(f"S{s} seed {seed} fold {k}: member record missing")
                te = np.asarray(rb["te"], dtype=int)
                if not np.array_equal(te, np.asarray(re_["te"], dtype=int)):
                    raise SystemExit(f"S{s} seed {seed} fold {k}: members have different test rows")
                pb, pe = np.asarray(rb["p"], float), np.asarray(re_["p"], float)
                for c, r, p in ((MEMBERS[0], rb, pb), (MEMBERS[1], re_, pe)):
                    m = regression_and_class_metrics(y[te], p, th)
                    dev = max(abs(m[x] - r[x]) for x in ALL_METRICS)
                    chk.append({"config": c, "sector": s, "seed": seed, "fold": k, "max |recomputed - record|": dev})
                    if dev > METRIC_TOL:
                        raise SystemExit(f"{c} S{s} seed {seed} fold {k}: recomputed metrics differ from the record ({dev})")
                m = regression_and_class_metrics(y[te], 0.5 * pb + 0.5 * pe, th)
                rows.append({"config": "ENS", "sector": s, "seed": seed, "fold": k} | {x: m[x] for x in ALL_METRICS})
    return pd.DataFrame(rows), pd.DataFrame(chk)


def ensemble_water(deltas: pd.DataFrame, flow_rate: float) -> pd.DataFrame:
    """delta_ENS = 0.5 x delta_B + 0.5 x delta_E per (sector, fold, minutes, row); box statistics per sector x amount."""
    key = ["sector", "fold", "minutes", "row"]
    b = deltas[deltas["config"] == MEMBERS[0]].set_index(key)["delta_vwc"]
    e = deltas[deltas["config"] == MEMBERS[1]].set_index(key)["delta_vwc"]
    if len(b) == 0 or len(b) != len(e) or not b.index.sort_values().equals(e.index.sort_values()) or b.index.has_duplicates:
        raise SystemExit("water deltas of the members do not match row by row")
    d = (0.5 * b + 0.5 * e.reindex(b.index)).rename("delta_vwc").reset_index()
    out = []
    for (s, mins), g in d.groupby(["sector", "minutes"]):
        v = g["delta_vwc"].to_numpy()
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        out.append({"config": "ENS", "sector": s, "minutes": mins, "added_litres": mins * flow_rate, "n": len(v),
                    "mean": v.mean(), "q1": q1, "median": med, "q3": q3, "min": v.min(), "max": v.max(),
                    "share_negative_pct": 100 * float(np.mean(v < 0)), "share_zero_pct": 100 * float(np.mean(v == 0))})
    return pd.DataFrame(out)


def decide(mae_ens: float, mae_e: float, loss_ens: int, loss_e: int, water_ok: bool) -> tuple[str, list[dict]]:
    """P7-D23: ENS replaces E only if all three conditions hold."""
    conds = [{"condition": "(1) lower mean sector MAE than E", "ENS": mae_ens, "E": mae_e, "holds": mae_ens < mae_e},
             {"condition": "(2) no more Table 3 losses at 2 d.p. than E", "ENS": loss_ens, "E": loss_e,
              "holds": loss_ens <= loss_e},
             {"condition": "(3) passes the water check", "ENS": "pass" if water_ok else "fail", "E": "pass",
              "holds": bool(water_ok)}]
    return ("ENS" if all(c["holds"] for c in conds) else CANDIDATE), conds


def wtl_cells(cfg: dict, u: pd.DataFrame, c: str) -> tuple[dict, pd.DataFrame]:
    """Win / tie / loss at 2 d.p. (reviewer rule P7-D21) from unrounded seed means, same rule as phase7_review72."""
    from src.evaluation.phase7_analysis import HIGHER
    cells, w = [], {"win": 0, "tie": 0, "loss": 0, "better": 0}
    for s in cfg["sectors"]:
        for m in TABLE3:
            mean = float(u[(u["config"] == c) & (u["sector"] == s)][m].mean())
            pub = float(cfg["paper_table3"][s][m])
            rd = round(mean, 2)
            cls = "tie" if rd == round(pub, 2) else ("win" if (rd > pub if HIGHER[m] else rd < pub) else "loss")
            better = mean > pub if HIGHER[m] else mean < pub
            w[cls] += 1
            w["better"] += int(better)
            cells.append({"config": c, "sector": s, "metric": m, "mean": mean, "mean at 2 d.p.": rd, "published": pub,
                          "at 2 d.p.": cls, "unrounded better": better})
    return {"config": c, "wins (2 d.p.)": w["win"], "ties (2 d.p.)": w["tie"], "losses (2 d.p.)": w["loss"],
            "better, unrounded": w["better"], "cells": len(cells)}, pd.DataFrame(cells)


def run(cfg: dict, records: Path) -> None:
    td = cfg["paths"]["tables_dir"]
    recs = full_records(records, list(MEMBERS))
    ens, chk = ensemble_units(cfg, recs)
    chk.to_csv(td / "phase7_74_member_check.csv", index=False)
    mem = pd.DataFrame([{"config": r["config"], "sector": r["sector"], "seed": r["seed"], "fold": r["fold"]} |
                        {x: r[x] for x in ALL_METRICS} for r in recs])
    u = units7(cfg, pd.concat([mem, ens], ignore_index=True), ["B", "E", "ENS"])
    mt = metric_table(cfg, u)
    mt.to_csv(td / "phase7_74_metrics.csv", index=False)
    lv = load_level(cfg, "L0")
    label = "ENS = 0.5 × B + 0.5 × E (equal weights, not tuned)"
    comp, summ = table3(cfg, u[u["config"] == "ENS"], label, lv[lv["algo"] == REPRO])
    comp.to_csv(td / "phase7_74_ENS_table3.csv", index=False)
    summ.to_csv(td / "phase7_74_table3_counts.csv", index=False)
    rows, cells = zip(*(wtl_cells(cfg, u, c) for c in ("B", "E", "ENS")))
    wtl = pd.DataFrame(list(rows))
    wtl.to_csv(td / "phase7_74_win_tie_loss.csv", index=False)
    pd.concat(cells).to_csv(td / "phase7_74_win_tie_loss_cells.csv", index=False)
    ch = paired_changes(cfg, u, [("ENS − E", "ENS", "E"), ("ENS − B", "ENS", "B")])
    ch.to_csv(td / "phase7_74_changes.csv", index=False)
    q = cfg["phase7"]["water"]
    wst = ensemble_water(pd.read_csv(td / "phase7_water_deltas.csv.gz"), q["flow_rate"])
    wst.to_csv(td / "phase7_74_water_boxstats.csv", index=False)
    water_ok = bool((wst["share_negative_pct"] == 0).all())
    mae = mt[mt["metric"] == "MAE"].groupby("config")["mean"].mean()
    loss = wtl.set_index("config")["losses (2 d.p.)"]
    cand, conds = decide(float(mae["ENS"]), float(mae["E"]), int(loss["ENS"]), int(loss["E"]), water_ok)
    cd = pd.DataFrame(conds)
    cd.to_csv(td / "phase7_74_candidate.csv", index=False)
    mo = ch[(ch["sector"] == "mean over sectors") & ch["metric"].isin(TABLE3)] \
        .pivot(index="change", columns="metric", values="mean_diff").round(4)
    wsum = wst.groupby("minutes")[["median", "share_negative_pct"]].agg({"median": "mean", "share_negative_pct": "max"})
    md = ("# Step 7.4: equal-weight ensemble of B and E (L0, seeds 42–46; recorded predictions, nothing trained)\n\n"
          f"Source: {records}. Members fixed by P7-D23. Member metrics recomputed from the recorded predictions with the "
          f"record metric code: max deviation {chk['max |recomputed - record|'].max():.2g} (tolerance {METRIC_TOL}).\n\n"
          "**Caveat:** the members were chosen on the same folds that are reported here (as D-41), so ENS is slightly "
          "optimistic.\n\n## Candidate rule (P7-D23)\n\n" + df_to_markdown(cd) +
          f"\n\n**Candidate for step 7.5: {cand}.**\n\n"
          "## Table 3 cells at the paper's precision (win / tie / loss at 2 d.p.; unrounded better beside)\n\n" +
          df_to_markdown(wtl) + "\n\n## Paired changes, mean over sectors (MAE: negative = ENS better)\n\n" +
          df_to_markdown(mo.reset_index()) +
          "\n\n## Water check (seed 42; Δ_ENS = 0.5 Δ_B + 0.5 Δ_E from the exact step 7.2 refits)\n\n" +
          f"Passed: **{'yes' if water_ok else 'NO'}** (largest share of negative Δ over sector × amount: "
          f"{wst['share_negative_pct'].max():.1f} %).\n\n" + df_to_markdown(wsum.round(4).reset_index()) +
          "\n\n## " + label + "\n\n" + df_to_markdown(comp) + "\n\n" + df_to_markdown(summ) + "\n")
    (td / "phase7_74.md").write_text(md, encoding="utf-8")
    print(wtl.to_string())
    print(mo.to_string())
    print(cd.to_string())
    print(f"water check passed: {water_ok}; candidate for step 7.5: {cand}")


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    ap.add_argument("--records", default=None, help="merged records (default: the phase7 out_dir L0/tasks.jsonl)")
    a = ap.parse_args(argv)
    cfg = load_config(PROJECT_ROOT / a.config)
    rec = Path(a.records) if a.records else PROJECT_ROOT / cfg["phase7"]["out_dir"] / cfg["phase7"]["level"] / "tasks.jsonl"
    run(cfg, rec)


if __name__ == "__main__":
    main()
