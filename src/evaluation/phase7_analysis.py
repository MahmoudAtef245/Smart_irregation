"""Phase 7 tables from recorded task records only (nothing is trained here).

Step 7.1 part (request c): the full 5-seed Table 3 comparison of an existing Phase 4 L0 configuration, in the
format of reports/supervisor/COMPARISON.md (D-51 (1) conventions):
    python -m src.evaluation.phase7_analysis --config configs/phase7.yaml --stage table3-existing --which F
-> reports/tables/phase7_F_table3.{csv,md}, phase7_F_table3_summary.csv

Conventions (identical to P-09, D-51 (1)):
- per sector: mean ± SD (ddof 1) over the 5 seed-level CV means (each = mean of the 5 outer-fold scores);
- "beats the published value": the 5-seed mean is strictly better than the printed Table 3 value (lower MAE;
  higher F1-macro, accuracy, R²); a cell whose mean rounded to the paper's 2 decimals equals the printed value is
  additionally marked "equal at 2 d.p." (P7-D08);
- "paper value inside the seed range": min ≤ published ≤ max over the 5 seed-level means;
- vs the reproduction: mean of the 5 paired seed differences (same folds per seed), "better in k/5 seeds".
Step 7.2 (written before any step 7.2 result was read): `--stage ablation` (metrics, Table 3 counts and the
paired effect decomposition per PHASE7_PLAN §4) and `water_response` (D-51 (3) for any configuration; run on
Kaggle through `python -m src.models.phase7 --stage water`, because XGBoost refits only reproduce on the
platform that trained them, P7-D17).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase4_tables import load_level
from src.models.phase4 import REPRO
from src.utils import PROJECT_ROOT, load_config

METRICS = ["F1_macro", "Accuracy", "MAE", "R2", "RMSE"]          # Table 3 order, then RMSE (no published value)
HIGHER = {"MAE": False, "RMSE": False, "R2": True, "F1_macro": True, "Accuracy": True}
TABLE3 = ["F1_macro", "Accuracy", "MAE", "R2"]


def ms(v: pd.Series) -> str:
    return f"{v.mean():.3f} ± {v.std(ddof=1):.3f}"


def table3(cfg: dict, units: pd.DataFrame, label: str, repro: pd.DataFrame | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per sector x metric comparison of one configuration's seed-level units with Table 3 (and the reproduction)."""
    prec = cfg["p09"]["paper_precision"] if "p09" in cfg else 2
    u = units.set_index(["sector", "seed"])
    rp = repro.set_index(["sector", "seed"]) if repro is not None else None
    rows = []
    for s in cfg["sectors"]:
        for m in METRICS:
            e = u.loc[s][m]
            if len(e) != len(cfg["seeds"]):
                raise SystemExit(f"{label} S{s}: {len(e)} seeds, expected {len(cfg['seeds'])}")
            pub = cfg["paper_table3"][s].get(m)
            row = {"sector": s, "metric": m, "published (Table 3, p. 11)": "not stated in the paper" if pub is None else pub,
                   f"{label} (mean ± SD, 5 seeds)": ms(e), "seed range": f"{e.min():.3f} to {e.max():.3f}"}
            if pub is None:
                row |= {"− published": "—", "− published (%)": "—", "outcome": "n/a", "published inside seed range": "n/a"}
            else:
                better = e.mean() > pub if HIGHER[m] else e.mean() < pub
                equal = round(float(e.mean()), prec) == round(float(pub), prec)
                row |= {"− published": f"{e.mean() - pub:+.3f}", "− published (%)": f"{100 * (e.mean() - pub) / pub:+.1f}",
                        "outcome": ("better" if better else "NOT better") + (" (equal at 2 d.p.)" if equal else ""),
                        "published inside seed range": "yes" if e.min() <= pub <= e.max() else "no"}
            if rp is not None:
                d = (e - rp.loc[s][m]).dropna()
                k = int(((d > 0) if HIGHER[m] else (d < 0)).sum())
                row |= {"our reproduction (mean ± SD)": ms(rp.loc[s][m]),
                        "− reproduction (mean of paired seeds)": f"{d.mean():+.3f}",
                        "better than reproduction": f"{'yes' if k == len(d) else 'NO'} ({k}/{len(d)} seeds)"}
            rows.append(row)
    comp = pd.DataFrame(rows)
    t3 = comp[comp["metric"].isin(TABLE3)]
    summ = [{"count": "cells where the mean beats the published value", "cells": len(t3),
             "n": int(t3["outcome"].str.startswith("better").sum())},
            {"count": "… of which equal at 2 d.p.", "cells": len(t3),
             "n": int((t3["outcome"].str.startswith("better") & t3["outcome"].str.contains("equal")).sum())},
            {"count": "cells not better but equal at 2 d.p.", "cells": len(t3),
             "n": int((t3["outcome"].str.startswith("NOT") & t3["outcome"].str.contains("equal")).sum())},
            {"count": "cells with the published value inside the seed range", "cells": len(t3),
             "n": int((t3["published inside seed range"] == "yes").sum())}]
    summ += [{"count": f"beats the published value: {m}", "cells": 5,
              "n": int(t3[t3["metric"] == m]["outcome"].str.startswith("better").sum())} for m in TABLE3]
    summ += [{"count": f"beats the published value: sector {s}", "cells": 4,
              "n": int(t3[t3["sector"] == s]["outcome"].str.startswith("better").sum())} for s in cfg["sectors"]]
    if rp is not None:
        summ += [{"count": "better than the reproduction in all seeds (Table 3 metrics)", "cells": len(t3),
                  "n": int(t3["better than reproduction"].str.startswith("yes").sum())}]
    return comp, pd.DataFrame(summ)


def table3_existing(cfg: dict, which: str) -> pd.DataFrame:
    """Request (c): Table 3 comparison of an existing Phase 4 L0 configuration (configs.<which>.phase4_record)."""
    a, t, f = cfg["phase7"]["configs"][which]["phase4_record"]
    u = load_level(cfg, "L0")
    units = u[(u["algo"] == a) & (u["target"] == t) & (u["fs"] == f)]
    label = f"{which} = {a}-{t}-{f}, existing Phase 4 run"
    comp, summ = table3(cfg, units, label, u[u["algo"] == REPRO])
    td = cfg["paths"]["tables_dir"]
    comp.to_csv(td / f"phase7_{which}_table3.csv", index=False)
    summ.to_csv(td / f"phase7_{which}_table3_summary.csv", index=False)
    (td / f"phase7_{which}_table3.md").write_text(
        f"# {label}: Table 3 comparison (L0, 5 seeds, records of tag v1.1-trackR)\n\n"
        "Source: `data/interim/phase4/L0/tasks.jsonl` via `phase4_tables.load_level`; published values from "
        "`configs/phase1.yaml` `paper_table3` (Table 3, p. 11). ± = SD (ddof 1) over the 5 seed-level CV means. "
        "Outcome = the 5-seed mean against the printed value; \"equal at 2 d.p.\" = equal after rounding to the "
        "paper's two decimals. Indicative comparison (protocol details and dataset version caveats as in "
        "COMPARISON.md).\n\n" + df_to_markdown(comp) + "\n\n" + df_to_markdown(summ) + "\n", encoding="utf-8")
    print(comp.to_string())
    print(summ.to_string())
    return comp


# ============================================================================ step 7.2: ablation (records only)
ABLATION = ["A", "B", "C", "D", "E", "F"]
ALL_METRICS = ["F1_macro", "Accuracy", "MAE", "R2", "RMSE", "max_abs_err", "bias"]
# Effect decomposition (PHASE7_PLAN §4, step 7.2 item 3): every difference paired by seed (same folds per seed).
EFFECTS = [("feature effect, XGB-mono (B − A)", "B", "A"), ("feature effect, ET (D − C)", "D", "C"),
           ("algorithm effect, F1 (D − B)", "D", "B"), ("algorithm effect, F0 (C − A)", "C", "A"),
           ("constraint effect, ET (E − D)", "E", "D"), ("constraint effect, XGB (B − F)", "B", "F")]


def load_records7(path: Path) -> pd.DataFrame:
    """Phase 7 task records (one row per task; metrics and identifiers only)."""
    from src.models.phase7 import read_records
    recs, bad = read_records(Path(path))
    if bad:
        raise SystemExit(f"{path}: {bad} unreadable lines; repair before analysis")
    keep = ["config", "kind", "algo", "target", "fs", "weighted", "sector", "seed", "fold", "n_trials", "time_s"]
    return pd.DataFrame([{k: r.get(k) for k in keep} | {m: r[m] for m in ALL_METRICS} |
                         {"commit": r.get("env", {}).get("commit"), "python": r.get("env", {}).get("python")}
                         for r in recs])


def units7(cfg: dict, recs: pd.DataFrame, configs: list[str]) -> pd.DataFrame:
    """Seed-level CV means (mean of the 5 outer folds) per (configuration, sector, seed); refuses incomplete units."""
    r = recs[recs["config"].isin(configs) & recs["seed"].isin(cfg["phase7"]["seeds"])]
    g = r.groupby(["config", "sector", "seed"])
    u = g[ALL_METRICS].mean()
    u["n_folds"] = g.size()
    u = u.reset_index()
    exp = len(cfg["phase7"]["folds"])
    short = u[u["n_folds"] != exp]
    missing = [(c, s) for c in configs for s in cfg["sectors"]
               if len(u[(u["config"] == c) & (u["sector"] == s)]) != len(cfg["phase7"]["seeds"])]
    if len(short) or missing:
        raise SystemExit(f"incomplete records: units without {exp} folds {short[['config', 'sector', 'seed']].values.tolist()}; "
                         f"(config, sector) without {len(cfg['phase7']['seeds'])} seeds {missing}")
    return u


def metric_table(cfg: dict, u: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for c in sorted(u["config"].unique()):
        for s in cfg["sectors"]:
            e = u[(u["config"] == c) & (u["sector"] == s)]
            for m in ALL_METRICS:
                v = e[m]
                rows.append({"config": c, "sector": s, "metric": m, "mean": v.mean(), "sd": v.std(ddof=1),
                             "min": v.min(), "max": v.max(), "mean ± SD": ms(v), "n_seeds": len(v)})
    return pd.DataFrame(rows)


def decomposition(cfg: dict, u: pd.DataFrame) -> pd.DataFrame:
    """Paired-by-seed differences x − y per sector and metric, plus the unweighted mean over sectors (R-55)."""
    rows = []
    for name, x, y in EFFECTS:
        if not {x, y} <= set(u["config"]):
            continue
        ux, uy = u[u["config"] == x].set_index(["sector", "seed"]), u[u["config"] == y].set_index(["sector", "seed"])
        for m in ALL_METRICS:
            per = []
            for s in cfg["sectors"]:
                d = (ux.loc[s][m] - uy.loc[s][m]).dropna()
                if m in HIGHER:
                    k = int(((d > 0) if HIGHER[m] else (d < 0)).sum())
                    kb = f"{k}/{len(d)}"
                else:
                    kb = "n/a"
                per.append(d.mean())
                rows.append({"effect": name, "x": x, "y": y, "metric": m, "sector": str(s), "mean_diff": d.mean(),
                             "sd_diff": d.std(ddof=1), "x better in seeds": kb})
            rows.append({"effect": name, "x": x, "y": y, "metric": m, "sector": "mean over sectors",
                         "mean_diff": float(np.mean(per)), "sd_diff": np.nan, "x better in seeds": "—"})
    return pd.DataFrame(rows)


def ablation(cfg: dict, records: Path) -> None:
    """Step 7.2 tables: metrics per configuration, Table 3 comparison and counts per configuration, effects."""
    recs = load_records7(records)
    envs = recs[recs["config"].isin(ABLATION)][["commit", "python"]].drop_duplicates()
    u = units7(cfg, recs, ABLATION)
    lv = load_level(cfg, "L0")
    repro = lv[lv["algo"] == REPRO]
    td = cfg["paths"]["tables_dir"]
    metric_table(cfg, u).to_csv(td / "phase7_ablation_metrics.csv", index=False)
    counts, md = [], []
    for c in ABLATION:
        sp = cfg["phase7"]["configs"][c]
        label = f"{c} = {sp['algo']}-{sp['target']}-{sp['fs']}"
        comp, summ = table3(cfg, u[u["config"] == c], label, repro)
        comp.to_csv(td / f"phase7_ablation_{c}_table3.csv", index=False)
        counts.append(summ.assign(config=c))
        md.append(f"## {label}\n\n" + df_to_markdown(comp) + "\n")
    cnt = pd.concat(counts).pivot(index="count", columns="config", values="n")
    cnt.to_csv(td / "phase7_ablation_table3_counts.csv")
    dec = decomposition(cfg, u)
    dec.to_csv(td / "phase7_ablation_decomposition.csv", index=False)
    head = ("# Step 7.2 ablation: Table 3 comparison per configuration (L0, seeds 42–46, 30 trials)\n\n"
            f"Source: Phase 7 task records ({records}); environment(s): {envs.values.tolist()}. "
            "R (the reproduction) = Phase 4 L0 records (laptop); its Kaggle refit check is in "
            "`phase7_water_identity.csv`. Conventions as in `phase7_F_table3.md`.\n\n")
    (td / "phase7_ablation_table3.md").write_text(head + "\n".join(md) + "\n## Counts\n\n" +
                                                  df_to_markdown(cnt.reset_index()) + "\n", encoding="utf-8")
    print(cnt.to_string())
    d = dec[(dec["sector"] == "mean over sectors") & dec["metric"].isin(TABLE3)]
    print(d.pivot(index="effect", columns="metric", values="mean_diff").round(4).to_string())


# ============================================================================ water response (any configuration)
def is_monotone(cfg: dict, cid: str) -> bool:
    """+1 on water_vol_to_24h (R, xgb_mono, et_mono and their -w / -f1sel variants): share(Δ < 0) must be 0."""
    if cid == "R":
        return True
    from src.models.phase7 import spec_of
    return spec_of(cfg, cid)["algo"] in ("xgb_mono", "et_mono")


def _water_task(cfg: dict, cid: str, s: int, fold: int, rec: dict) -> tuple[dict, list[pd.DataFrame]]:
    """Refit one seed-42 fold model from its recorded hyperparameters, check it reproduces the recorded test
    predictions, then add water (D-51 (3)); returns the identity row and the deltas. Runs in a worker."""
    from src.models import phase7 as p7
    from src.models.adamo import make_adamo
    from src.models.phase4 import outer_folds
    from src.models.zoo import W
    from src.utils import set_seeds
    q = cfg["phase7"]["water"]
    seed = q["seed"]
    fs = "F0" if cid == "R" else p7.spec_of(cfg, cid)["fs"]
    d = p7.get_data(cfg, s, fs)
    tr, te = outer_folds(cfg, d, seed, False)[fold]
    if not np.array_equal(np.asarray(rec["te"]), te):
        raise SystemExit(f"{cid} S{s} fold {fold}: recorded test rows differ from the folds")
    set_seeds(seed)
    if cid == "R":
        mdl = make_adamo(cfg, d["feats"], seed).fit(d["Xraw"].iloc[tr], d["y"][tr])
        pred = lambda Xr, Xf: mdl.predict(Xr)  # noqa: E731
    else:
        spec = p7.spec_of(cfg, cid)
        c = p7.make_model(cfg, spec, rec["params_raw"], d["feats"], seed, s)
        if spec.get("weighted"):
            c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr],
                  sample_weight=p7.class_weights(d["ycls"][tr], cfg["phase7"]["weight_clip"]))
        else:
            c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])
        pred = c.predict
    Xr, Xf = d["Xraw"].iloc[te].copy(), d["Xff"].iloc[te].copy()
    p0 = np.asarray(pred(Xr, Xf), float)
    diff = float(np.max(np.abs(p0 - np.asarray(rec["p"], float))))
    ident = {"config": cid, "sector": s, "seed": seed, "fold": fold, "rows": len(te),
             "max_abs_diff_vs_recorded": diff, "reproduces": diff <= q["identity_tol"]}
    out = []
    for mins in q["minutes"]:
        Xr2, Xf2 = Xr.copy(), Xf.copy()
        Xr2[W] = Xr2[W] + mins * q["flow_rate"]
        Xf2[W] = Xf2[W] + mins * q["flow_rate"]
        out.append(pd.DataFrame({"config": cid, "sector": s, "fold": fold, "minutes": mins, "row": te,
                                 "delta_vwc": np.asarray(pred(Xr2, Xf2), float) - p0}))
    return ident, out


def water_response(cfg: dict, records: Path, configs: list[str], out_dir: Path, workers: int,
                   r_pred_dir: Path | None) -> pd.DataFrame:
    """D-51 (3) for any Phase 7 configuration (plan §4, step 7.2 item 4), seed 42, all sectors and folds.
    ``R`` = the Adamo reproduction, compared with its Phase 4 records (``r_pred_dir``: Phase 4 pred/*.npz).
    Writes phase7_water_{identity,boxstats}.csv and phase7_water_deltas.csv.gz to ``out_dir``. Fails loudly if a
    refit does not reproduce its record or a monotone configuration ever lowers the prediction."""
    from joblib import Parallel, delayed, parallel_config
    from src.models import phase7 as p7
    q = cfg["phase7"]["water"]
    recs, _ = p7.read_records(Path(records))
    by = {(r["config"], r["sector"], r["fold"]): r for r in recs if r["seed"] == q["seed"] and r["config"] in configs}
    jobs = []
    for cid in configs:
        for s in cfg["sectors"]:
            for k in cfg["phase7"]["folds"]:
                if cid == "R":
                    if r_pred_dir is None:
                        continue
                    z = np.load(Path(r_pred_dir) / f"{REPRO}__level__F0__s{s}__seed{q['seed']}__fold{k}.npz")
                    jobs.append((cid, s, k, {"te": z["te"], "p": z["p"]}))
                elif (cid, s, k) in by:
                    jobs.append((cid, s, k, by[(cid, s, k)]))
    if not jobs:
        raise SystemExit("no seed-42 records for the requested configurations")
    print(f"water response: {len(jobs)} refits, {workers} workers", flush=True)
    with parallel_config(backend="loky", inner_max_num_threads=1):
        res = Parallel(n_jobs=workers, return_as="generator_unordered")(
            delayed(_water_task)(cfg, c, s, k, r) for c, s, k, r in jobs)
        ident, deltas = [], []
        for i, (idr, out) in enumerate(res, 1):
            ident.append(idr)
            deltas += out
            print(f"  {i}/{len(jobs)} {idr['config']} S{idr['sector']} fold {idr['fold']}: "
                  f"max |refit - record| = {idr['max_abs_diff_vs_recorded']:.2e}", flush=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    idf = pd.DataFrame(ident).sort_values(["config", "sector", "fold"])
    dd = pd.concat(deltas, ignore_index=True)
    stats = []
    for (c, s, mins), g in dd.groupby(["config", "sector", "minutes"]):
        v = g["delta_vwc"].to_numpy()
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        stats.append({"config": c, "sector": s, "minutes": mins, "added_litres": mins * q["flow_rate"], "n": len(v),
                      "mean": v.mean(), "q1": q1, "median": med, "q3": q3, "min": v.min(), "max": v.max(),
                      "share_negative_pct": 100 * float(np.mean(v < 0)), "share_zero_pct": 100 * float(np.mean(v == 0)),
                      "monotone": is_monotone(cfg, c)})
    st = pd.DataFrame(stats)
    idf.to_csv(out_dir / "phase7_water_identity.csv", index=False)
    st.to_csv(out_dir / "phase7_water_boxstats.csv", index=False)
    dd.to_csv(out_dir / "phase7_water_deltas.csv.gz", index=False)
    print(st.groupby(["config", "minutes"])[["median", "share_negative_pct"]].mean().round(4).to_string())
    bad_id = idf[~idf["reproduces"]]
    bad_mono = st[st["monotone"] & (st["share_negative_pct"] > 0)]
    if len(bad_id):
        print("REFIT DOES NOT REPRODUCE THE RECORD:\n" + bad_id.to_string())
    if len(bad_mono):
        print("MONOTONE CONFIGURATION WITH NEGATIVE WATER RESPONSE:\n" + bad_mono.to_string())
    if len(bad_id) or len(bad_mono):
        raise SystemExit("water check FAILED (tables written)")
    print("water check passed: every refit reproduces its record; no monotone configuration ever lowers the prediction")
    return st


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    ap.add_argument("--stage", required=True, choices=["table3-existing", "ablation"])
    ap.add_argument("--which", default="F")
    ap.add_argument("--records", default=None, help="merged Phase 7 tasks.jsonl (default: phase7.out_dir/L0)")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    rec = Path(a.records) if a.records else PROJECT_ROOT / cfg["phase7"]["out_dir"] / "L0" / "tasks.jsonl"
    if a.stage == "table3-existing":
        table3_existing(cfg, a.which)
    else:
        ablation(cfg, rec)


if __name__ == "__main__":
    main()
