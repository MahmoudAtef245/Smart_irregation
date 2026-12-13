"""Phase 8 step 8.1c (P8-D24): confirmation of arm R24 (E-res-pg) and ET-Eng-M (E-pg) on fresh seeds 47-51
under the purge (outer and inner), sectors 1, 2, 4, 5, and the pre-registered main-model rule.

Written and committed before any seeds 47-51 purged record or confirmation water check was read. Trains nothing
except the refits of the water check, which rebuild recorded models from their recorded hyperparameters.

    python -m src.evaluation.phase8_confirm --stage water    # (b): seed-47 purged refits + added water (laptop)
    python -m src.evaluation.phase8_confirm --stage tables   # (a), the rule outcome, metrics and "beats" tables

Rule (P8-D24). R24 becomes the main model of the paper material if, on seeds 47-51 under the purge,
(a) its mean MAE over sectors 1, 2, 4, 5 (per sector: mean over seeds of the mean over folds; then the unweighted
mean of the four sectors) is strictly lower than that of E-pg AND of Persist-24h, and
(b) it passes the water check: every seed-47 refit (strict purge on the outer training rows, as in the run)
reproduces its recorded test predictions (max |diff| <= identity_tol) and no sector x amount cell has a negative
predicted response. Otherwise E stays the main model. The "beats" table is reported but not used by the rule.

Outputs (reports/tables/):
- phase8_conf_water_identity.csv / _boxstats.csv / _deltas.csv.gz   the water check (E-res-pg and E-pg)
- phase8_81c_fold_metrics.csv      every metric per (protocol, model, sector, seed, fold); purged seeds 47-51,
                                   plus the purged seeds 42-46 rows of step 8.1b for side-by-side display
- phase8_81c_metrics.csv           mean and SD over seeds per (protocol, model, sector)
- phase8_81c_rule.csv              (a) per sector and over the four sectors, (b), and the outcome
- phase8_81c_beats.csv             the pre-registered "beats" rows on seeds 47-51 (not used by the rule)
- phase8_81c.md                    all of the above, readable
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase7_analysis import ALL_METRICS
from src.evaluation.phase7_confirm75 import fold_rows
from src.evaluation.phase7_store import read_all
from src.evaluation.phase8_baselines import CONFIRM, PURGED, baseline_rows, beats_table
from src.utils import load_config

R24, EPG = "E-res-pg", "E-pg"                 # configuration IDs of the runs
NAMES = {R24: "E-res", EPG: "E"}               # display names (as in step 8.1b: E-res = arm R24, E = ET-Eng-M)
CONF_SEEDS = [47, 48, 49, 50, 51]
CODE_COMMIT = "b47d7904144b6a652fbc58fb412610ef88e5f90f"
PG_CONF = "purged, seeds 47–51"
P24 = "Persist-24h"


# ============================================================================================ records
def conf_records(cfg: dict, recs: list[dict] | None = None) -> list[dict]:
    """The seeds 47-51 records of E-res-pg and E-pg. Refuses unless exactly 25 records exist per configuration x
    sector (sectors 1, 2, 4, 5; seeds 47-51; folds 0-4), each from commit b47d790 (P8-D24)."""
    recs = read_all(cfg, [R24, EPG]) if recs is None else recs
    out = [r for r in recs if r["config"] in (R24, EPG) and r["seed"] in CONF_SEEDS]
    errs = []
    for c in (R24, EPG):
        for s in cfg["phase8"]["pg_sectors"]:
            got = sorted((r["seed"], r["fold"]) for r in out if r["config"] == c and r["sector"] == s)
            want = sorted((sd, k) for sd in CONF_SEEDS for k in cfg["phase7"]["folds"])
            if got != want:
                errs.append(f"{c} S{s}: {len(got)} records, expected {len(want)} (seeds 47-51 x folds 0-4)")
    bad = sorted({(r.get("env") or {}).get("commit") for r in out} - {CODE_COMMIT})
    if bad:
        errs.append(f"records from other commits: {bad}")
    extra = [r["key"] for r in out if r["sector"] not in cfg["phase8"]["pg_sectors"]]
    if extra:
        errs.append(f"records outside sectors 1, 2, 4, 5: {extra[:3]}")
    if errs:
        raise SystemExit("P8-D24 records incomplete or wrong:\n  " + "\n  ".join(errs))
    return out


# ============================================================================================ water check (b)
def purged_train_rows(cfg: dict, d: dict, seed: int, fold: int) -> tuple[np.ndarray, np.ndarray]:
    """Outer (training, test) rows of a strictly purged task, exactly as ``phase7.run_task7`` builds them."""
    from src.models import phase4
    from src.models.phase7 import strict_purge
    tr, te = phase4.outer_folds(cfg, d, seed, False)[fold]
    return strict_purge(tr, te, len(d["y"]), cfg["phase7"]["purge_rows"]), te


def water_task_pg(cfg: dict, cid: str, s: int, fold: int, rec: dict) -> tuple[dict, list[pd.DataFrame]]:
    """Refit one purged fold model of seed ``rec['seed']`` from its recorded hyperparameters (strict purge on the
    outer training rows), check it reproduces the recorded test predictions, then add water as in step 7.2."""
    from src.models import phase7 as p7
    from src.models.zoo import W
    from src.utils import set_seeds
    q = cfg["phase7"]["water"]
    seed = int(rec["seed"])
    spec = p7.spec_of(cfg, cid)
    if spec.get("purge") != "strict" or spec.get("weighted"):
        raise SystemExit(f"{cid}: water_task_pg handles unweighted strictly purged configurations only")
    d = p7.get_data(cfg, s, spec["fs"])
    tr, te = purged_train_rows(cfg, d, seed, fold)
    if not np.array_equal(np.asarray(rec["te"]), te):
        raise SystemExit(f"{cid} S{s} fold {fold}: recorded test rows differ from the folds")
    if int(rec["train_rows"]) != len(tr):
        raise SystemExit(f"{cid} S{s} fold {fold}: {len(tr)} purged training rows, the record has {rec['train_rows']}")
    set_seeds(seed)
    c = p7.make_model(cfg, spec, rec["params_raw"], d["feats"], seed, s)
    c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])
    Xr, Xf = d["Xraw"].iloc[te].copy(), d["Xff"].iloc[te].copy()
    p0 = np.asarray(c.predict(Xr, Xf), float)
    diff = float(np.max(np.abs(p0 - np.asarray(rec["p"], float))))
    ident = {"config": cid, "sector": s, "seed": seed, "fold": fold, "rows": len(te), "train_rows": len(tr),
             "max_abs_diff_vs_recorded": diff, "reproduces": diff <= q["identity_tol"]}
    out = []
    for mins in q["minutes"]:
        Xr2, Xf2 = Xr.copy(), Xf.copy()
        Xr2[W] = Xr2[W] + mins * q["flow_rate"]
        Xf2[W] = Xf2[W] + mins * q["flow_rate"]
        out.append(pd.DataFrame({"config": cid, "sector": s, "fold": fold, "minutes": mins, "row": te,
                                 "delta_vwc": np.asarray(c.predict(Xr2, Xf2), float) - p0}))
    return ident, out


def water_box(cfg: dict, dd: pd.DataFrame) -> pd.DataFrame:
    """Box statistics per (config, sector, minutes), as in step 7.2."""
    q = cfg["phase7"]["water"]
    rows = []
    for (c, s, mins), g in dd.groupby(["config", "sector", "minutes"]):
        v = g["delta_vwc"].to_numpy()
        q1, med, q3 = np.percentile(v, [25, 50, 75])
        rows.append({"config": c, "sector": s, "minutes": mins, "added_litres": mins * q["flow_rate"], "n": len(v),
                     "mean": v.mean(), "q1": q1, "median": med, "q3": q3, "min": v.min(), "max": v.max(),
                     "share_negative_pct": 100 * float(np.mean(v < 0)), "share_zero_pct": 100 * float(np.mean(v == 0))})
    return pd.DataFrame(rows)


def run_water(cfg: dict, seed: int, workers: int) -> None:
    """(b): seed-``seed`` refits of every E-res-pg and E-pg sector-fold model; tables to reports/tables/."""
    from joblib import Parallel, delayed, parallel_config
    recs = conf_records(cfg)
    jobs = [(r["config"], r["sector"], r["fold"], r) for r in recs if r["seed"] == seed]
    jobs.sort(key=lambda j: (j[0], j[1], j[2]))
    print(f"P8-D24 water check: {len(jobs)} purged refits (seed {seed}), {workers} workers", flush=True)
    with parallel_config(backend="loky", inner_max_num_threads=1):
        res = Parallel(n_jobs=workers, return_as="generator_unordered")(
            delayed(water_task_pg)(cfg, c, s, k, r) for c, s, k, r in jobs)
        ident, deltas = [], []
        for i, (idr, out) in enumerate(res, 1):
            ident.append(idr)
            deltas += out
            print(f"  {i}/{len(jobs)} {idr['config']} S{idr['sector']} fold {idr['fold']}: "
                  f"max |refit - record| = {idr['max_abs_diff_vs_recorded']:.2e}", flush=True)
    td = cfg["paths"]["tables_dir"]
    idf = pd.DataFrame(ident).sort_values(["config", "sector", "fold"])
    dd = pd.concat(deltas, ignore_index=True)
    st = water_box(cfg, dd)
    idf.to_csv(td / "phase8_conf_water_identity.csv", index=False)
    st.to_csv(td / "phase8_conf_water_boxstats.csv", index=False)
    dd.to_csv(td / "phase8_conf_water_deltas.csv.gz", index=False)
    print(st.groupby(["config", "minutes"])[["median", "share_negative_pct"]].mean().round(4).to_string())


def water_verdict(ident: pd.DataFrame, box: pd.DataFrame, cid: str, cfg: dict) -> dict:
    """(b) for one configuration: all refits reproduce, and no negative response in any cell."""
    i, b = ident[ident["config"] == cid], box[box["config"] == cid]
    n_exp = len(cfg["phase8"]["pg_sectors"]) * len(cfg["phase7"]["folds"])
    cells_exp = len(cfg["phase8"]["pg_sectors"]) * len(cfg["phase7"]["water"]["minutes"])
    complete = len(i) == n_exp and len(b) == cells_exp
    reproduces = bool(complete and i["reproduces"].all())
    no_negative = bool(complete and (b["share_negative_pct"] == 0).all())
    return {"config": cid, "refits": len(i), "refits expected": n_exp, "refits reproducing": int(i["reproduces"].sum()),
            "max |refit − record|": float(i["max_abs_diff_vs_recorded"].max()) if len(i) else np.nan,
            "cells": len(b), "max share negative (%)": float(b["share_negative_pct"].max()) if len(b) else np.nan,
            "passes": reproduces and no_negative}


# ============================================================================================ tables
def conf_rows(cfg: dict) -> pd.DataFrame:
    """Fold rows on purged seeds 47-51 (E-res, E, Persist-24h, Persist-Last) and the purged seeds 42-46 rows of the
    same models from step 8.1b (display only)."""
    from src.evaluation.phase8_81b import all_rows
    pgs = cfg["phase8"]["pg_sectors"]
    new = fold_rows(cfg, conf_records(cfg), [R24, EPG], None, CONF_SEEDS, pgs)
    new["config"] = new["config"].map(NAMES)
    fb = baseline_rows(cfg)
    pers = fb[(fb["protocol"] == CONFIRM) & fb["config"].isin(["Persist-Last", P24]) & fb["sector"].isin(pgs)]
    if sorted(pers["seed"].unique()) != CONF_SEEDS:
        raise SystemExit("persistence records of seeds 47-51 incomplete")
    new = pd.concat([new, pers[["config", "sector", "seed", "fold", *ALL_METRICS]]], ignore_index=True)
    new["protocol"] = PG_CONF
    f, _ = all_rows(cfg)
    old = f[(f["protocol"] == PURGED) & f["config"].isin(["E-res", "E-RL", "E", "ENS", P24, "Persist-Last"])]
    return pd.concat([new, old[["protocol", "config", "sector", "seed", "fold", *ALL_METRICS]]], ignore_index=True)


def sector_mae(f: pd.DataFrame, protocol: str, model: str) -> pd.Series:
    """Per sector: mean over seeds of the mean MAE over folds."""
    g = f[(f["protocol"] == protocol) & (f["config"] == model)]
    return g.groupby(["sector", "seed"])["MAE"].mean().groupby(level="sector").mean()


def rule_table(f: pd.DataFrame, water: dict, cfg: dict) -> tuple[pd.DataFrame, dict]:
    """(a) per sector and over sectors 1, 2, 4, 5; (b); the outcome (P8-D24)."""
    pgs = cfg["phase8"]["pg_sectors"]
    m = {x: sector_mae(f, PG_CONF, x).reindex(pgs) for x in ("E-res", "E", P24)}
    for x, v in m.items():
        if v.isna().any():
            raise SystemExit(f"rule: {x} has no MAE in some sector")
    rows = [{"sector": s, **{f"MAE {x}": m[x][s] for x in m}} for s in pgs]
    mean4 = {x: float(np.mean(m[x].to_numpy())) for x in m}
    rows.append({"sector": "mean of 1, 2, 4, 5", **{f"MAE {x}": mean4[x] for x in m}})
    a_e, a_p = mean4["E-res"] < mean4["E"], mean4["E-res"] < mean4[P24]
    a = bool(a_e and a_p)
    b = bool(water["passes"])
    out = {"(a) E-res mean < E mean": bool(a_e), "(a) E-res mean < Persist-24h mean": bool(a_p), "(a)": a,
           "(b) water check passed": b,
           "outcome": ("R24 (E-res) becomes the main model of the paper material" if a and b else
                       "ET-Eng-M (E) stays the main model; R24 is reported in the exploratory section"),
           **{f"mean MAE {x} (sectors 1, 2, 4, 5)": mean4[x] for x in m}}
    return pd.DataFrame(rows), out


def conf_beats(f: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """The four pre-registered comparisons on purged seeds 47-51 (reported; not used by the rule)."""
    return pd.concat([beats_table(f, cfg, {PG_CONF: (["E-res"], [P24, "E"])}),
                      beats_table(f, cfg, {PG_CONF: (["E"], [P24, "E-res"])})], ignore_index=True)


def metrics_table(f: pd.DataFrame) -> pd.DataFrame:
    g = f.groupby(["protocol", "config", "sector", "seed"])[ALL_METRICS].mean()
    m = g.groupby(level=["protocol", "config", "sector"]).agg(["mean", "std"])
    m.columns = [f"{a} {b}" for a, b in m.columns]
    return m.reset_index()


def run_tables(cfg: dict) -> dict:
    td = cfg["paths"]["tables_dir"]
    f = conf_rows(cfg)
    ident = pd.read_csv(td / "phase8_conf_water_identity.csv")
    box = pd.read_csv(td / "phase8_conf_water_boxstats.csv")
    wv = pd.DataFrame([water_verdict(ident, box, c, cfg) for c in (R24, EPG)])
    rule, out = rule_table(f, wv.set_index("config").loc[R24].to_dict(), cfg)
    be = conf_beats(f, cfg)
    met = metrics_table(f)
    f.to_csv(td / "phase8_81c_fold_metrics.csv", index=False)
    met.to_csv(td / "phase8_81c_metrics.csv", index=False)
    rule_csv = rule.copy()
    for k, v in out.items():
        rule_csv[k] = v
    rule_csv.to_csv(td / "phase8_81c_rule.csv", index=False)
    be.to_csv(td / "phase8_81c_beats.csv", index=False)
    wv.to_csv(td / "phase8_81c_water_verdict.csv", index=False)
    wmed = box.assign(config=box["config"].map(NAMES)).pivot_table(index=["config", "minutes"], columns="sector",
                                                                     values="median").reset_index()
    md = ["# Phase 8 step 8.1c: confirmation of arm R24 on seeds 47–51 under the purge (P8-D24)", "",
          "Pre-registered rule (P8-D24): R24 becomes the main model if (a) its mean MAE over sectors 1, 2, 4, 5 is "
          "lower than E's and Persist-24h's on purged seeds 47–51, and (b) it passes the water check (seed-47 purged "
          "refits reproduce their records; no negative response). The \"beats\" table is reported, not used.", "",
          f"**Outcome: {out['outcome']}.**", "",
          f"(a) E-res < E: {out['(a) E-res mean < E mean']}; E-res < Persist-24h: "
          f"{out['(a) E-res mean < Persist-24h mean']}; (b) water check passed: {out['(b) water check passed']}.", "",
          "## (a) MAE, purged seeds 47–51 (per sector: mean over seeds of the fold mean)", "", df_to_markdown(rule), "",
          "## (b) Water check (seed-47 purged refits)", "", df_to_markdown(wv), "",
          "Median predicted rise (% VWC) per sector:", "", df_to_markdown(wmed), "",
          "## \"Beats\" on purged seeds 47–51 (lower mean MAE AND better in ≥ 20 of 25 pairs; not used by the rule)",
          "", df_to_markdown(be), "",
          "## Every metric, mean ± SD over seeds (purged seeds 47–51; purged seeds 42–46 from step 8.1b for "
          "comparison)", "", df_to_markdown(met), ""]
    (td / "phase8_81c.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:9]))
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    ap.add_argument("--stage", required=True, choices=["water", "tables"])
    ap.add_argument("--seed", type=int, default=CONF_SEEDS[0], help="water: seed of the refits (P8-D24: 47)")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    if a.stage == "water":
        run_water(cfg, a.seed, a.workers)
    else:
        run_tables(cfg)


if __name__ == "__main__":
    main()
