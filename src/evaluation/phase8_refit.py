"""Phase 8 step 8.2 (P8-D29): the refits behind the paper's SHAP figure and the Ridge water-response table.

Every refit rebuilds a recorded fold model from its recorded hyperparameters and is used only if its test
predictions equal the record exactly (max |refit - record| <= phase8.paper.refit_tol). Nothing is tuned.

    python -m src.evaluation.phase8_refit --stage shap  [--configs E-res-pg E-pg] [--workers N] [--tag laptop]
    python -m src.evaluation.phase8_refit --stage ridge-water [--workers N]

SHAP (P8-D29 (1)): the seed-42 purged fold models of ET-Eng-M-Res24 (E-res-pg) and ET-Eng-M (E-pg), sectors 1, 2,
4, 5, folds 0-4, built with the strict purge on the outer training rows exactly as in the run. shap.TreeExplainer on
the fitted Extra Trees, on up to ``shap_rows`` test rows per fold drawn with numpy.random.default_rng(shap_rng_seed)
without replacement. For E-res-pg the explained output is the tree part (the residual over o(t)).

Ridge water (P8-D29 (2)): the seed-42 refits of Ridge-Base / Ridge-Eng (extended grid, recorded alpha), unpurged and
purged, then +10 ... +180 min x 1.1 L/min added to water_vol_to_24h, as in step 7.2.

Outputs (reports/tables/):
- phase8_82_shap_identity_<tag>.csv, phase8_82_shap_<tag>.csv   (mean |SHAP| per config, sector, fold, feature)
- phase8_82_ridge_water_identity.csv, phase8_82_ridge_water_boxstats.csv
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd

from src.utils import load_config

SHAP_SEED_ROWS = "rows explained"


# ============================================================================================ SHAP
def shap_records(cfg: dict, cids: list[str]) -> list[dict]:
    """The seed-42 purged records of ``cids``: exactly one per (config, sector 1/2/4/5, fold 0-4), else stop."""
    from src.evaluation.phase7_store import read_all
    P = cfg["phase8"]["paper"]
    recs = [r for r in read_all(cfg, cids) if r["seed"] == P["refit_seed"]]
    want = {(c, s, k) for c in cids for s in cfg["phase8"]["pg_sectors"] for k in cfg["phase7"]["folds"]}
    got = [(r["config"], r["sector"], r["fold"]) for r in recs]
    if sorted(got) != sorted(want):
        raise SystemExit(f"SHAP: {len(got)} seed-{P['refit_seed']} records, expected {len(want)} (one per config x "
                         f"sector x fold); missing {sorted(want - set(got))[:4]}")
    return sorted(recs, key=lambda r: (r["config"], r["sector"], r["fold"]))


def refit_purged(cfg: dict, rec: dict):
    """Rebuild the purged fold model of ``rec``; return (candidate, data, test rows, max |refit - record|)."""
    from src.evaluation.phase8_confirm import purged_train_rows
    from src.models import phase7 as p7
    from src.utils import set_seeds
    cid, s, seed, fold = rec["config"], int(rec["sector"]), int(rec["seed"]), int(rec["fold"])
    spec = p7.spec_of(cfg, cid)
    if spec.get("purge") != "strict" or spec.get("weighted"):
        raise SystemExit(f"{cid}: only unweighted strictly purged configurations are refitted here")
    d = p7.get_data(cfg, s, spec["fs"])
    tr, te = purged_train_rows(cfg, d, seed, fold)
    if not np.array_equal(np.asarray(rec["te"]), te) or int(rec["train_rows"]) != len(tr):
        raise SystemExit(f"{rec['key']}: test or training rows differ from the record")
    set_seeds(seed)
    c = p7.make_model(cfg, spec, rec["params_raw"], d["feats"], seed, s)
    c.fit(d["Xraw"].iloc[tr], d["Xff"].iloc[tr], d["y"][tr])
    p = np.asarray(c.predict(d["Xraw"].iloc[te], d["Xff"].iloc[te]), float)
    return c, d, te, float(np.max(np.abs(p - np.asarray(rec["p"], float))))


def shap_task(cfg: dict, rec: dict) -> tuple[dict, pd.DataFrame]:
    """Refit one fold model, check identity, then mean |SHAP| per feature on the sampled test rows."""
    import shap
    P = cfg["phase8"]["paper"]
    c, d, te, diff = refit_purged(cfg, rec)
    ok = diff <= P["refit_tol"]
    ident = {"config": rec["config"], "sector": rec["sector"], "seed": rec["seed"], "fold": rec["fold"],
             "test_rows": len(te), "max_abs_diff_vs_recorded": diff, "reproduces": ok}
    X = c._x(d["Xraw"].iloc[te], d["Xff"].iloc[te], c.features)
    n = min(P["shap_rows"], len(te))
    rows = np.sort(np.random.default_rng(P["shap_rng_seed"]).choice(len(te), size=n, replace=False))
    ex = shap.TreeExplainer(c.model)
    sv = np.asarray(ex.shap_values(X.iloc[rows], check_additivity=False), float)
    raw = np.asarray(c.model.predict(X.iloc[rows]), float)
    add_err = float(np.max(np.abs(sv.sum(axis=1) + float(np.ravel(ex.expected_value)[0]) - raw)))
    ident |= {SHAP_SEED_ROWS: n, "max additivity error": add_err}
    out = pd.DataFrame({"config": rec["config"], "sector": rec["sector"], "fold": rec["fold"], "feature": c.features,
                        "mean_abs_shap": np.abs(sv).mean(axis=0), "rows": n})
    return ident, out


def run_shap(cfg: dict, cids: list[str], workers: int, tag: str) -> None:
    from joblib import Parallel, delayed, parallel_config
    recs = shap_records(cfg, cids)
    # deepest models first, so the slow tasks do not end up last
    recs.sort(key=lambda r: -(r["params_raw"].get("max_depth") or 99) * r["params_raw"].get("n_estimators", 1))
    print(f"SHAP: {len(recs)} refits ({', '.join(cids)}), {workers} workers, tag {tag}", flush=True)
    with parallel_config(backend="loky", inner_max_num_threads=1):
        res = Parallel(n_jobs=workers, return_as="generator_unordered")(delayed(shap_task)(cfg, r) for r in recs)
        ident, vals = [], []
        for i, (idr, v) in enumerate(res, 1):
            ident.append(idr)
            vals.append(v)
            print(f"  {i}/{len(recs)} {idr['config']} S{idr['sector']} fold {idr['fold']}: max |refit - record| = "
                  f"{idr['max_abs_diff_vs_recorded']:.2e}, additivity {idr['max additivity error']:.1e}", flush=True)
    td = cfg["paths"]["tables_dir"]
    idf = pd.DataFrame(ident).sort_values(["config", "sector", "fold"])
    idf.to_csv(td / f"phase8_82_shap_identity_{tag}.csv", index=False)
    pd.concat(vals, ignore_index=True).sort_values(["config", "sector", "fold", "feature"]).to_csv(
        td / f"phase8_82_shap_{tag}.csv", index=False)
    print(idf.groupby("config").agg(refits=("reproduces", "size"), reproduce=("reproduces", "sum"),
                                    max_diff=("max_abs_diff_vs_recorded", "max")).to_string())


# ============================================================================================ Ridge water
def ridge_records(cfg: dict) -> list[dict]:
    """The seed-42 records of the extended-grid Ridge configurations (one per config x sector x fold)."""
    from src.models.phase7 import read_records
    from src.models.phase8_baselines import record_path
    P, P8 = cfg["phase8"]["paper"], cfg["phase8"]
    out = []
    for cid in P["ridge_water_configs"]:
        spec = P8["configs"][cid]
        recs = [r for r in read_records(record_path(cfg, spec["run"]))[0]
                if r["config"] == cid and r["seed"] == P["refit_seed"]]
        sectors = P8["pg_sectors"] if spec.get("purge") == "strict" else list(cfg["sectors"])
        want = sorted((s, k) for s in sectors for k in cfg["phase7"]["folds"])
        if sorted((r["sector"], r["fold"]) for r in recs) != want:
            raise SystemExit(f"{cid}: seed-{P['refit_seed']} records incomplete ({len(recs)}, expected {len(want)})")
        out += recs
    return out


def ridge_water_task(cfg: dict, rec: dict) -> tuple[dict, list[pd.DataFrame]]:
    from src.models import phase4
    from src.models.phase7 import get_data, strict_purge
    from src.models.phase8_baselines import RidgeBaseline
    from src.models.zoo import W
    q, P8 = cfg["phase7"]["water"], cfg["phase8"]
    spec = P8["configs"][rec["config"]]
    s, seed, fold = int(rec["sector"]), int(rec["seed"]), int(rec["fold"])
    d = get_data(cfg, s, spec["fs"])
    tr, te = phase4.outer_folds(cfg, d, seed, False)[fold]
    if spec.get("purge") == "strict":
        tr = strict_purge(tr, te, len(d["y"]), cfg["phase7"]["purge_rows"])
    if not np.array_equal(np.asarray(rec["te"]), te) or int(rec["train_rows"]) != len(tr):
        raise SystemExit(f"{rec['key']}: test or training rows differ from the record")
    m = RidgeBaseline(d["feats"], P8["categorical"], rec["alpha"]).fit(d["Xraw"].iloc[tr], d["y"][tr])
    X = d["Xraw"].iloc[te].copy()
    p0 = m.predict(X)
    diff = float(np.max(np.abs(p0 - np.asarray(rec["p"], float))))
    ident = {"config": rec["config"], "sector": s, "seed": seed, "fold": fold, "alpha": rec["alpha"], "rows": len(te),
             "max_abs_diff_vs_recorded": diff, "reproduces": diff <= cfg["phase8"]["paper"]["refit_tol"]}
    out = []
    for mins in q["minutes"]:
        X2 = X.copy()
        X2[W] = X2[W] + mins * q["flow_rate"]
        out.append(pd.DataFrame({"config": rec["config"], "sector": s, "fold": fold, "minutes": mins, "row": te,
                                 "delta_vwc": m.predict(X2) - p0}))
    return ident, out


def run_ridge_water(cfg: dict, workers: int) -> None:
    from joblib import Parallel, delayed, parallel_config
    from src.evaluation.phase8_confirm import water_box
    recs = ridge_records(cfg)
    print(f"Ridge water: {len(recs)} refits, {workers} workers", flush=True)
    with parallel_config(backend="loky", inner_max_num_threads=1):
        res = Parallel(n_jobs=workers)(delayed(ridge_water_task)(cfg, r) for r in recs)
    ident = pd.DataFrame([a for a, _ in res]).sort_values(["config", "sector", "fold"])
    box = water_box(cfg, pd.concat([x for _, b in res for x in b], ignore_index=True))
    td = cfg["paths"]["tables_dir"]
    ident.to_csv(td / "phase8_82_ridge_water_identity.csv", index=False)
    box.to_csv(td / "phase8_82_ridge_water_boxstats.csv", index=False)
    print(ident.groupby("config").agg(refits=("reproduces", "size"), reproduce=("reproduces", "sum"),
                                      max_diff=("max_abs_diff_vs_recorded", "max")).to_string())
    print(box.groupby("config")[["share_negative_pct", "share_zero_pct"]].max().to_string())


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    ap.add_argument("--stage", required=True, choices=["shap", "ridge-water"])
    ap.add_argument("--configs", nargs="*", default=None, help="shap: configuration IDs (default: paper.shap_configs)")
    ap.add_argument("--tag", default="laptop", help="shap: output name suffix (laptop / kaggle)")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    if a.stage == "shap":
        run_shap(cfg, a.configs or cfg["phase8"]["paper"]["shap_configs"], a.workers, a.tag)
    else:
        run_ridge_water(cfg, a.workers)


if __name__ == "__main__":
    main()
