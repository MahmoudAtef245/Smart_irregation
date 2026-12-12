"""Phase 7 step 7.3 tables from recorded task records only (nothing is trained here).

Written and committed before any step 7.3 result was read (P7-D19, P7-D20). Reuses the step 7.2 functions of
``phase7_analysis`` (seed-level units, Table 3 comparison) and the shared metric code; edits nothing.

    python -m src.evaluation.phase7_analysis73 --config configs/phase7.yaml --stage 3a
    python -m src.evaluation.phase7_analysis73 --config configs/phase7.yaml --stage 3bc

--stage 3a (PHASE7_PLAN §4 step 7.3 3a; definition audit, sensitivity analysis only, the primary definition does
not change, P7-D09). On the recorded outer-test predictions of A–E (step 7.2 records):
- ``primary``  per fold, labels = union of the fold's true and predicted classes, zero_division=0, mean of folds
               (recomputed and checked against the recorded F1_macro, tolerance 1e-12);
- ``fixed5``   per fold, labels = all 5 classes, zero_division=0, mean of folds;
- ``pooled``   per seed, one score on the 5 folds' pooled predictions (union labels);
- ``weighted`` support-weighted F1 per fold (union labels), mean of folds;
each summarised per (configuration, sector) as mean ± SD over seeds 42–46, next to accuracy (fold mean) and the
published F1 and accuracy, with the flag "F1 > accuracy".
Per class (union labels per fold, mean over folds then seeds): F1, true support, the class's share of the macro mean
(F1_c / number of labels in the fold) and its share of the shortfall (1 − F1_c) / number of labels; the shares sum
to the primary F1 and to 1 − primary F1. Confusion matrices per (configuration, sector), seeds and folds pooled,
counts and row-normalised.
Outputs: phase7_3a_definitions.csv, phase7_3a_per_class.csv, phase7_3a_confusion.csv, phase7_3a.md.

--stage 3bc (3b class weights, 3c F1-aware trial choice; P7-D19). Configurations D-w, E-w, D-f1sel, E-f1sel, D-rt
next to D and E of step 7.2:
- metrics (mean ± SD over seeds) and the Table 3 comparison and counts per configuration (P-09 conventions);
- paired changes, by seed: D-w − D, E-w − E (3b); D-f1sel − D-rt, E-f1sel − E (3c); per sector and the
  unweighted mean over sectors, k/5 seeds better;
- 3c: how often the F1-aware choice equals the MAE choice (per configuration and sector);
- D-rt checks: (i) against D of step 7.2 (same code, same platform): same test rows, same tuned parameters,
  max |Δ prediction| per task; this is the criterion (P7-D19); (ii) against the Phase 4 L0 ET-level-F1 predictions
  (laptop), max |Δ prediction| per task, reported only (expected not identical, P7-D17).
Outputs: phase7_73_metrics.csv, phase7_73_<c>_table3.csv, phase7_73_table3_counts.csv, phase7_73_changes.csv,
phase7_73_f1sel_choice.csv, phase7_73_drt_check.csv, phase7_73.md; added on reviewer request before any 7.3 result
(P7-D21): phase7_73_weights_per_class.csv (per-class F1 before / after weights, S2 Stress highlighted),
phase7_73_drt_vs_d_metrics.csv (D-rt − D per sector and metric), phase7_73_win_tie_loss(_cells).csv. The water response of the new configurations
comes from the Kaggle water stage (``phase7 --stage water --configs D-w E-w D-f1sel E-f1sel``).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

from src.data.audit import df_to_markdown
from src.evaluation.phase4_tables import load_level
from src.evaluation.phase7_analysis import (ALL_METRICS, HIGHER, TABLE3, load_records7, metric_table, ms, table3,
                                            units7)
from src.features.trackm import agronomic_class
from src.models.phase4 import REPRO
from src.models.phase7 import get_data, read_records, spec_of
from src.utils import PROJECT_ROOT, load_config

CLASSES = [0, 1, 2, 3, 4]
CLASS_NAMES = {0: "Danger", 1: "Stress", 2: "Optimal", 3: "Excess", 4: "Saturation"}
AUDIT_CONFIGS = ["A", "B", "C", "D", "E"]
NEW73 = ["D-rt", "D-w", "E-w", "D-f1sel", "E-f1sel"]
CHANGES73 = [("3b weights, ET (D-w − D)", "D-w", "D"), ("3b weights, monotone ET (E-w − E)", "E-w", "E"),
             ("3c F1-aware choice, ET (D-f1sel − D-rt)", "D-f1sel", "D-rt"),
             ("3c F1-aware choice, monotone ET (E-f1sel − E)", "E-f1sel", "E")]
ID_TOL = 1e-12


# ============================================================================ helpers
def full_records(path: Path, configs: list[str]) -> list[dict]:
    """Complete records (with te, p, params) of the given configurations; refuses unreadable lines."""
    recs, bad = read_records(Path(path))
    if bad:
        raise SystemExit(f"{path}: {bad} unreadable lines; repair before analysis")
    return [r for r in recs if r["config"] in configs]


def classes_of(cfg: dict, r: dict) -> tuple[np.ndarray, np.ndarray]:
    """True and predicted agronomic classes of one record's outer test fold (Table 2 thresholds, A-08)."""
    data = get_data(cfg, r["sector"], spec_of(cfg, r["config"])["fs"])
    te = np.asarray(r["te"], dtype=int)
    th = cfg["thresholds"][r["sector"]]
    return agronomic_class(data["y"][te], th), agronomic_class(np.asarray(r["p"], dtype=float), th)


def paired_changes(cfg: dict, u: pd.DataFrame, pairs: list[tuple[str, str, str]]) -> pd.DataFrame:
    """Paired-by-seed differences x − y per sector and metric, plus the unweighted mean over sectors."""
    rows = []
    for name, x, y in pairs:
        if not {x, y} <= set(u["config"]):
            raise SystemExit(f"{name}: records of {x} or {y} missing")
        ux, uy = u[u["config"] == x].set_index(["sector", "seed"]), u[u["config"] == y].set_index(["sector", "seed"])
        for m in ALL_METRICS:
            per = []
            for s in cfg["sectors"]:
                d = (ux.loc[s][m] - uy.loc[s][m]).dropna()
                kb = (f"{int(((d > 0) if HIGHER[m] else (d < 0)).sum())}/{len(d)}" if m in HIGHER else "n/a")
                per.append(d.mean())
                rows.append({"change": name, "x": x, "y": y, "metric": m, "sector": str(s), "mean_diff": d.mean(),
                             "sd_diff": d.std(ddof=1), "x better in seeds": kb})
            rows.append({"change": name, "x": x, "y": y, "metric": m, "sector": "mean over sectors",
                         "mean_diff": float(np.mean(per)), "sd_diff": np.nan, "x better in seeds": "—"})
    return pd.DataFrame(rows)


# ============================================================================ 3a: definition audit
def audit_3a(cfg: dict, records: Path) -> None:
    """F1 definitions, per-class F1 and confusion matrices on the recorded A–E predictions (no training)."""
    recs = full_records(records, AUDIT_CONFIGS)
    seeds = cfg["phase7"]["seeds"]
    fold_rows, class_rows, pooled = [], [], {}
    conf = {}
    for r in recs:
        if r["seed"] not in seeds:
            continue
        ct, cp = classes_of(cfg, r)
        lab = np.union1d(ct, cp)
        prim = f1_score(ct, cp, average="macro", labels=lab, zero_division=0)
        if abs(prim - r["F1_macro"]) > ID_TOL:
            raise SystemExit(f"{r['key']}: recomputed primary F1 {prim} != recorded {r['F1_macro']}")
        fold_rows.append({"config": r["config"], "sector": r["sector"], "seed": r["seed"], "fold": r["fold"],
                          "primary": prim, "Accuracy": r["Accuracy"],
                          "fixed5": f1_score(ct, cp, average="macro", labels=CLASSES, zero_division=0),
                          "weighted": f1_score(ct, cp, average="weighted", labels=lab, zero_division=0)})
        per = f1_score(ct, cp, average=None, labels=lab, zero_division=0)
        for c, f in zip(lab, per):
            class_rows.append({"config": r["config"], "sector": r["sector"], "seed": r["seed"], "fold": r["fold"],
                               "class": int(c), "f1": f, "support": int((ct == c).sum()),
                               "share_of_macro": f / len(lab), "share_of_shortfall": (1 - f) / len(lab)})
        k = (r["config"], r["sector"], r["seed"])
        pooled.setdefault(k, ([], []))
        pooled[k][0].append(ct)
        pooled[k][1].append(cp)
        ck = (r["config"], r["sector"])
        conf.setdefault(ck, np.zeros((5, 5), dtype=int))
        for a, b in zip(ct, cp):
            conf[ck][a, b] += 1
    fd = pd.DataFrame(fold_rows)
    n_exp = len(AUDIT_CONFIGS) * len(cfg["sectors"]) * len(seeds) * len(cfg["phase7"]["folds"])
    if len(fd) != n_exp:
        raise SystemExit(f"3a: {len(fd)} fold records, expected {n_exp}")
    sd = fd.groupby(["config", "sector", "seed"])[["primary", "fixed5", "weighted", "Accuracy"]].mean().reset_index()
    pl = []
    for (c, s, seed), (cts, cps) in pooled.items():
        ct, cp = np.concatenate(cts), np.concatenate(cps)
        pl.append({"config": c, "sector": s, "seed": seed,
                   "pooled": f1_score(ct, cp, average="macro", labels=np.union1d(ct, cp), zero_division=0)})
    sd = sd.merge(pd.DataFrame(pl), on=["config", "sector", "seed"])
    rows = []
    for (c, s), g in sd.groupby(["config", "sector"]):
        pub = cfg["paper_table3"][s]
        acc = g["Accuracy"]
        for d in ["primary", "fixed5", "pooled", "weighted"]:
            v = g[d]
            rows.append({"config": c, "sector": s, "definition": d, "F1 mean": v.mean(), "F1 sd": v.std(ddof=1),
                         "F1 (mean ± SD)": ms(v), "Accuracy (mean ± SD)": ms(acc),
                         "F1 > accuracy (means)": bool(v.mean() > acc.mean()),
                         "published F1 (Table 3, p. 11)": pub["F1_macro"],
                         "published accuracy (Table 3, p. 11)": pub["Accuracy"],
                         "published F1 > accuracy": bool(pub["F1_macro"] > pub["Accuracy"]),
                         "beats published F1": bool(v.mean() > pub["F1_macro"])})
    defs = pd.DataFrame(rows)
    cd = pd.DataFrame(class_rows)
    pc = (cd.groupby(["config", "sector", "seed", "class"])[["f1", "support", "share_of_macro", "share_of_shortfall"]]
          .mean().groupby(["config", "sector", "class"]).mean().reset_index())
    # a class absent from some folds: its shares are averaged over the folds where it is a label (documented)
    pc["class name"] = pc["class"].map(CLASS_NAMES)
    cm = []
    for (c, s), M in conf.items():
        for a in range(5):
            tot = M[a].sum()
            for b in range(5):
                cm.append({"config": c, "sector": s, "true": CLASS_NAMES[a], "pred": CLASS_NAMES[b],
                           "count": int(M[a, b]), "row share": (M[a, b] / tot) if tot else np.nan})
    td = cfg["paths"]["tables_dir"]
    defs.to_csv(td / "phase7_3a_definitions.csv", index=False)
    pc.to_csv(td / "phase7_3a_per_class.csv", index=False)
    pd.DataFrame(cm).to_csv(td / "phase7_3a_confusion.csv", index=False)
    piv = defs.pivot_table(index=["config", "sector"], columns="definition", values="F1 mean").round(3)
    flag = defs.pivot_table(index=["sector"], columns="definition", values="F1 > accuracy (means)", aggfunc="sum")
    md = ("# Step 7.3a: F1-macro definition audit (sensitivity analysis only; the primary definition is unchanged)\n\n"
          f"Source: {records} (A–E, seeds {seeds}). Primary recomputed and equal to the recorded F1 in every fold.\n\n"
          "## F1 by definition (mean over seeds)\n\n" + df_to_markdown(piv.reset_index()) +
          "\n\n## Number of configurations (of A–E) whose F1 mean exceeds their accuracy mean, per sector\n\n" +
          df_to_markdown(flag.reset_index()) + "\n\nPublished F1 > accuracy in sectors " +
          str([s for s in cfg["sectors"] if cfg["paper_table3"][s]["F1_macro"] > cfg["paper_table3"][s]["Accuracy"]]) +
          ".\n\n## Per-class F1 (mean over folds and seeds)\n\n" +
          df_to_markdown(pc.pivot_table(index=["config", "sector"], columns="class name", values="f1")
                         .round(3).reset_index()) + "\n")
    (td / "phase7_3a.md").write_text(md, encoding="utf-8")
    print(piv.to_string())
    print(flag.to_string())


# ============================================================================ 3b / 3c
def drt_check(cfg: dict, recs: list[dict]) -> pd.DataFrame:
    """D-rt vs D (step 7.2, same platform; the criterion) and vs the Phase 4 ET-level-F1 predictions (reported)."""
    by = {(r["config"], r["sector"], r["seed"], r["fold"]): r for r in recs}
    a, t, f = cfg["phase7"]["configs"]["D-rt"]["phase4_record"]
    pdir = PROJECT_ROOT / "data" / "interim" / "phase4" / "L0" / "pred"
    rows = []
    for (c, s, seed, k), r in sorted(by.items()):
        if c != "D-rt":
            continue
        d = by.get(("D", s, seed, k))
        row = {"sector": s, "seed": seed, "fold": k}
        if d is None:
            row |= {"vs D: same test rows": None, "vs D: same parameters": None, "vs D: max |Δp|": np.nan}
        else:
            row |= {"vs D: same test rows": r["te"] == d["te"], "vs D: same parameters": r["params_raw"] == d["params_raw"],
                    "vs D: max |Δp|": float(np.max(np.abs(np.asarray(r["p"]) - np.asarray(d["p"]))))}
        z = pdir / f"{a}__{t}__{f}__s{s}__seed{seed}__fold{k}.npz"
        if z.exists():
            q = np.load(z)
            same = np.array_equal(np.asarray(q["te"], dtype=int), np.asarray(r["te"], dtype=int))
            row |= {"vs Phase 4: same test rows": bool(same),
                    "vs Phase 4: max |Δp|": float(np.max(np.abs(q["p"] - np.asarray(r["p"])))) if same else np.nan}
        else:
            row |= {"vs Phase 4: same test rows": None, "vs Phase 4: max |Δp|": np.nan}
        rows.append(row)
    out = pd.DataFrame(rows)
    out["vs D: identical"] = (out["vs D: same test rows"] == True) & (out["vs D: same parameters"] == True) & \
        (out["vs D: max |Δp|"] <= ID_TOL)
    out["vs Phase 4: identical"] = out["vs Phase 4: max |Δp|"] <= ID_TOL
    return out


def stage_3bc(cfg: dict, records: Path) -> None:
    """Metrics, Table 3 comparison, paired changes, 3c choice counts and the D-rt checks."""
    configs = ["D", "E"] + NEW73
    recs_df = load_records7(records)
    u = units7(cfg, recs_df, configs)
    lv = load_level(cfg, "L0")
    repro = lv[lv["algo"] == REPRO]
    td = cfg["paths"]["tables_dir"]
    metric_table(cfg, u[u["config"].isin(NEW73)]).to_csv(td / "phase7_73_metrics.csv", index=False)
    counts, md = [], []
    for c in NEW73:
        sp = spec_of(cfg, c)
        label = f"{c} = {sp['algo']}-{sp['target']}-{sp['fs']}" + (" weighted" if sp.get("weighted") else "") + \
            (f" (F1-aware choice on {cfg['phase7']['configs'][c]['base']} trials)" if sp["kind"] == "f1sel" else "")
        comp, summ = table3(cfg, u[u["config"] == c], label, repro)
        comp.to_csv(td / f"phase7_73_{c}_table3.csv", index=False)
        counts.append(summ.assign(config=c))
        md.append(f"## {label}\n\n" + df_to_markdown(comp) + "\n")
    cnt = pd.concat(counts).pivot(index="count", columns="config", values="n")[NEW73]
    cnt.to_csv(td / "phase7_73_table3_counts.csv")
    ch = paired_changes(cfg, u, CHANGES73)
    ch.to_csv(td / "phase7_73_changes.csv", index=False)
    full = full_records(records, ["D", "D-rt", "D-f1sel", "E-f1sel"])
    sel = pd.DataFrame([{"config": r["config"], "sector": r["sector"], "seed": r["seed"], "fold": r["fold"],
                         "equal": bool(r["f1sel_equals_mae_choice"])} for r in full if r["config"].endswith("f1sel")])
    selt = sel.groupby(["config", "sector"])["equal"].agg(["sum", "size"]).reset_index() \
        .rename(columns={"sum": "F1 choice = MAE choice (tasks)", "size": "tasks"})
    selt.to_csv(td / "phase7_73_f1sel_choice.csv", index=False)
    drt = drt_check(cfg, full)
    drt.to_csv(td / "phase7_73_drt_check.csv", index=False)
    mo = ch[(ch["sector"] == "mean over sectors") & ch["metric"].isin(TABLE3)] \
        .pivot(index="change", columns="metric", values="mean_diff").round(4)
    head = ("# Step 7.3b/c: class weights and F1-aware trial choice (L0, seeds 42–46, 30 trials)\n\n"
            f"Source: {records}. R = Phase 4 L0 reproduction. Conventions as in `phase7_ablation_table3.md`.\n\n"
            "## Table 3 counts\n\n" + df_to_markdown(cnt.reset_index()) +
            "\n\n## Paired changes, mean over sectors (MAE: negative = first better)\n\n" + df_to_markdown(mo.reset_index()) +
            "\n\n## 3c: F1-aware choice equal to the MAE choice\n\n" + df_to_markdown(selt) +
            f"\n\n## D-rt checks\n\nvs D of step 7.2 (criterion, P7-D19): {int(drt['vs D: identical'].sum())}/{len(drt)} "
            f"tasks identical, max |Δp| = {drt['vs D: max |Δp|'].max():.3g}.  \n"
            f"vs Phase 4 laptop (reported only, P7-D17): {int(drt['vs Phase 4: identical'].sum())}/{len(drt)} identical, "
            f"max |Δp| = {drt['vs Phase 4: max |Δp|'].max():.3g}.\n\n")
    pcw = per_class_weights(cfg, records)
    pcw.to_csv(td / "phase7_73_weights_per_class.csv", index=False)
    dvd = drt_vs_d_metrics(cfg, u)
    dvd.to_csv(td / "phase7_73_drt_vs_d_metrics.csv", index=False)
    from src.evaluation.phase7_review72 import win_tie_loss
    wtl, wtl_cells = win_tie_loss(cfg, NEW73, prefix="phase7_73")
    wtl.to_csv(td / "phase7_73_win_tie_loss.csv", index=False)
    wtl_cells.to_csv(td / "phase7_73_win_tie_loss_cells.csv", index=False)
    head += ("## Table 3 cells at the paper's precision (win / tie / loss at 2 d.p.; unrounded better beside)\n\n" +
             df_to_markdown(wtl) + "\n\n## 3b: per-class F1 before and after class weights (S2 Stress highlighted)\n\n" +
             df_to_markdown(pcw.round(3)) +
             "\n\n## 3c baseline: D-rt (its own MAE-selected trials) vs D of step 7.2, per sector and metric\n\n"
             "The 3c change for D is D-f1sel − D-rt: same trials, only the selection rule differs.\n\n" +
             df_to_markdown(dvd.round(4)) + "\n\n")
    (td / "phase7_73.md").write_text(head + "\n".join(md), encoding="utf-8")
    print(cnt.to_string())
    print(mo.to_string())
    print(selt.to_string())
    print(f"D-rt vs D: {int(drt['vs D: identical'].sum())}/{len(drt)} identical; "
          f"vs Phase 4: {int(drt['vs Phase 4: identical'].sum())}/{len(drt)} identical")


# ============================================================================ reviewer requests (2026-12-12, before 7.3 results)
WEIGHT_PAIRS = [("D", "D-w"), ("E", "E-w")]


def per_class_weights(cfg: dict, records: Path) -> pd.DataFrame:
    """Per-class F1 before (D, E) and after (D-w, E-w) class weights, every sector; union labels per fold, mean over
    folds then seeds (as 3a). S2 Stress is flagged: the one class the weights can plausibly help (the others are
    either common or absent from the training folds, phase7_3a_rare_class_training.csv)."""
    recs = full_records(records, [c for pr in WEIGHT_PAIRS for c in pr])
    rows = []
    for r in recs:
        if r["seed"] not in cfg["phase7"]["seeds"]:
            continue
        ct, cp = classes_of(cfg, r)
        lab = np.union1d(ct, cp)
        for c, f in zip(lab, f1_score(ct, cp, average=None, labels=lab, zero_division=0)):
            rows.append({"config": r["config"], "sector": r["sector"], "seed": r["seed"], "class": int(c), "f1": f,
                         "support": int((ct == c).sum())})
    d = pd.DataFrame(rows).groupby(["config", "sector", "seed", "class"]).mean().groupby(
        ["config", "sector", "class"]).agg(f1=("f1", "mean"), f1_sd=("f1", "std"), support=("support", "mean")).reset_index()
    out = []
    for base, w in WEIGHT_PAIRS:
        b, x = d[d["config"] == base].set_index(["sector", "class"]), d[d["config"] == w].set_index(["sector", "class"])
        for (s, c) in sorted(set(b.index) | set(x.index)):
            fb = b["f1"].get((s, c), np.nan)
            fx = x["f1"].get((s, c), np.nan)
            out.append({"pair": f"{w} vs {base}", "sector": s, "class": CLASS_NAMES[c],
                        "mean true rows per fold": b["support"].get((s, c), np.nan),
                        f"F1 before ({base})": fb, f"F1 after ({w})": fx, "change": fx - fb,
                        "highlight": "S2 Stress (weights can plausibly help)" if (s == 2 and c == 1) else ""})
    return pd.DataFrame(out)


def drt_vs_d_metrics(cfg: dict, u: pd.DataFrame) -> pd.DataFrame:
    """Per sector and Table 3 metric: mean over seeds of D (step 7.2) and D-rt, and the difference D-rt − D."""
    rows = []
    for s in cfg["sectors"]:
        for m in TABLE3:
            a = u[(u["config"] == "D") & (u["sector"] == s)][m].mean()
            b = u[(u["config"] == "D-rt") & (u["sector"] == s)][m].mean()
            rows.append({"sector": s, "metric": m, "D (step 7.2)": a, "D-rt (step 7.3)": b, "D-rt − D": b - a})
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    ap.add_argument("--stage", choices=["3a", "3bc"], required=True)
    ap.add_argument("--records", default=None, help="merged tasks.jsonl (default: <phase7.out_dir>/L0/tasks.jsonl)")
    a = ap.parse_args(argv)
    cfg = load_config(PROJECT_ROOT / a.config)
    rec = Path(a.records) if a.records else PROJECT_ROOT / cfg["phase7"]["out_dir"] / "L0" / "tasks.jsonl"
    audit_3a(cfg, rec) if a.stage == "3a" else stage_3bc(cfg, rec)


if __name__ == "__main__":
    main()
