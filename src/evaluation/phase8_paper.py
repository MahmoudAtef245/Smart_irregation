"""Phase 8 step 8.2: the paper tables (reports/paper/phase8/*.csv + .md), from recorded predictions and the
verified refit tables only (P8-D28 ... P8-D30). Trains nothing.

    python -m src.evaluation.phase8_paper [--shap-tag laptop|kaggle]

Main model: ET-Eng-M-Res24 (E-res / E-res-pg), chosen by the P8-D24 rule; ET-Eng-M (E / E-pg) next to it in every
main table. Purged CV first (seeds 42-46, then the confirmation on 47-51), grouped CV next to it ("standard but
optimistic", P8-D17). Sector 3 is not estimable under the purge (P7-D26).

Every number is computed here from these sources (the evidence map in PAPER_NUMBERS.md names them per number):
- reports/tables/phase8_81b_fold_metrics.csv  fold metrics, every model and baseline, seeds 42-46 (both protocols)
                                              and the grouped-CV confirmation on seeds 47-51
- reports/tables/phase8_81c_fold_metrics.csv  purged seeds 47-51 (E-res, E, Persist-24h, Persist-Last)
- Phase 7 records of D-w, E-w, D-f1sel, E-f1sel (grouped CV, seeds 42-46), and of E-res-pg / E-pg (per class)
- the water tables (phase7_water_*, phase7_73_water_*, phase7_74_water_*, phase8_res_water_*, phase8_conf_water_*,
  phase8_82_ridge_water_*), phase8_irrigation_*, phase8_81b_beats / phase8_81c_beats, phase8_82_shap_<tag>
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase7_analysis import ALL_METRICS
from src.evaluation.phase8_baselines import CONFIRM, PURGED, UNPURGED
from src.evaluation.phase8_confirm import PG_CONF
from src.utils import PROJECT_ROOT, load_config

# ---------------------------------------------------------------------------------------------- names
NAMES = {  # record / table ID -> paper name (P8 §3 "Names", P8-D28)
    "E-res": "ET-Eng-M-Res24", "E-RL": "ET-Eng-M-ResLast", "E": "ET-Eng-M", "ENS": "ENS (ET-Eng-M + XGB-Eng-M)",
    "A": "XGB-Base-M", "B": "XGB-Eng-M", "C": "ET-Base", "D": "ET-Eng", "F": "XGB-Eng",
    "D-w": "ET-Eng-W", "E-w": "ET-Eng-M-W", "D-f1sel": "ET-Eng-F1sel", "E-f1sel": "ET-Eng-M-F1sel",
    "Ridge-Base": "Ridge-Base", "Ridge-Eng": "Ridge-Eng", "Persist-24h": "Persist-24h", "Persist-Last": "Persist-Last",
}
RES24, ETM, ENS, P24, PL = (NAMES[k] for k in ("E-res", "E", "ENS", "Persist-24h", "Persist-Last"))
RESL = NAMES["E-RL"]
F1S = ["D-w", "E-w", "D-f1sel", "E-f1sel"]
PROT = {PURGED: "purged CV, seeds 42–46", PG_CONF: "purged CV, seeds 47–51 (confirmation)",
        UNPURGED: "grouped CV, seeds 42–46", CONFIRM: "grouped CV, seeds 47–51 (confirmation)"}
P_PG, P_PGC, P_GR, P_GRC = PROT[PURGED], PROT[PG_CONF], PROT[UNPURGED], PROT[CONFIRM]
OPTIMISTIC = "standard but optimistic"
NOT_EST = "not estimable under the purge"
MAIN_ORDER = [RES24, ETM, ENS, NAMES["B"], NAMES["A"], NAMES["Ridge-Eng"], NAMES["Ridge-Base"], P24, PL]
GROUPED_EXTRA = [NAMES[k] for k in ("D", "C", "F", "D-w", "E-w", "D-f1sel", "E-f1sel")]
METRIC_LABEL = {"MAE": "MAE (% VWC)", "RMSE": "RMSE (% VWC)", "R2": "R²", "F1_macro": "F1-macro",
                "Accuracy": "accuracy", "max_abs_err": "max. abs. error (% VWC)", "bias": "bias (% VWC)"}
HIGHER_BETTER = {"MAE": False, "RMSE": False, "R2": True, "F1_macro": True, "Accuracy": True,
                 "max_abs_err": False, "bias": None}
CLASS_NAMES = ["Danger", "Stress", "Optimal", "Excess", "Saturation"]
ROLE = {RES24: "main model (P8-D24 rule; defined after the step 8.1 results, confirmed on seeds 47–51)",
        ETM: "main comparison model", ENS: "candidate selected by the pre-registered Phase 7 rule (post hoc)",
        RESL: "exploratory (not confirmed on fresh seeds)", P24: "baseline (main comparison)", PL: "baseline"}


def tables_dir(cfg: dict) -> Path:
    return cfg["paths"]["tables_dir"]


def paper_dir(cfg: dict) -> Path:
    d = PROJECT_ROOT / cfg["phase8"]["paper"]["out_dir"]
    d.mkdir(parents=True, exist_ok=True)
    return d


def ms(m: float, s: float, nd: int = 3) -> str:
    return f"{m:.{nd}f} ± {s:.{nd}f}" if np.isfinite(s) else f"{m:.{nd}f}"


# ---------------------------------------------------------------------------------------------- fold metrics
def f1s_rows(cfg: dict) -> pd.DataFrame:
    """Grouped-CV fold rows of the F1-oriented strategies (Phase 7 step 7.3), from their records."""
    from src.evaluation.phase7_confirm75 import fold_rows
    from src.evaluation.phase7_store import read_all
    recs = [r for r in read_all(cfg, F1S) if r["seed"] in cfg["phase7"]["seeds"]]
    return fold_rows(cfg, recs, F1S, None, cfg["phase7"]["seeds"], list(cfg["sectors"])).assign(protocol=UNPURGED)


def fold_metrics(cfg: dict) -> pd.DataFrame:
    """Every fold row used by the paper, with paper names and paper protocol labels."""
    td = tables_dir(cfg)
    a = pd.read_csv(td / "phase8_81b_fold_metrics.csv")
    a = a[~a["config"].str.contains("13-value")]
    c = pd.read_csv(td / "phase8_81c_fold_metrics.csv")
    c = c[c["protocol"] == PG_CONF]
    f = pd.concat([a, c, f1s_rows(cfg)], ignore_index=True)
    f["model"] = f["config"].map(NAMES)
    if f["model"].isna().any():
        raise SystemExit(f"unnamed configurations: {sorted(f.loc[f['model'].isna(), 'config'].unique())}")
    f["protocol"] = f["protocol"].map(PROT)
    dup = f.duplicated(["protocol", "model", "sector", "seed", "fold"])
    if dup.any():
        raise SystemExit(f"{int(dup.sum())} duplicate fold rows")
    return f


def seed_means(f: pd.DataFrame) -> pd.DataFrame:
    return f.groupby(["protocol", "model", "sector", "seed"])[ALL_METRICS].mean().reset_index()


def summary(f: pd.DataFrame) -> pd.DataFrame:
    """Mean and SD over seeds of the fold-mean metric, per (protocol, model, sector); plus the unweighted mean of
    sectors 1, 2, 4, 5 (sector "1,2,4,5": mean over seeds of the four-sector mean; SD over seeds of it)."""
    sm = seed_means(f)
    sm4 = (sm[sm["sector"].isin([1, 2, 4, 5])].groupby(["protocol", "model", "seed"])
           .agg({**{m: "mean" for m in ALL_METRICS}, "sector": "nunique"}).reset_index())
    sm4 = sm4[sm4["sector"] == 4].assign(sector="1,2,4,5")
    sm = pd.concat([sm.assign(sector=sm["sector"].astype(str)), sm4], ignore_index=True)
    long = sm.melt(["protocol", "model", "sector", "seed"], ALL_METRICS, "metric")
    return (long.groupby(["protocol", "model", "sector", "metric"])["value"]
            .agg(mean="mean", sd=lambda v: v.std(ddof=1), n_seeds="size").reset_index())


def pivot_md(sv: pd.DataFrame, metric: str, cols: list[tuple[str, str]], models: list[str], nd: int = 3) -> str:
    """Markdown table: rows = models, columns = (protocol, sector) pairs, cells mean ± SD."""
    rows = []
    for mdl in models:
        r = {"model": mdl}
        for p, s in cols:
            g = sv[(sv["protocol"] == p) & (sv["sector"] == s) & (sv["model"] == mdl) & (sv["metric"] == metric)]
            r[f"{'purged' if p.startswith('purged') else 'grouped'} S{s}"] = (
                ms(g["mean"].iloc[0], g["sd"].iloc[0], nd) if len(g) else ("—" if s != "3" else NOT_EST))
        rows.append(r)
    return df_to_markdown(pd.DataFrame(rows))


# ---------------------------------------------------------------------------------------------- tables
def t_dataset(cfg: dict) -> pd.DataFrame:
    """Per sector: crop, thresholds, rows, period (published preprocessed files) and the target class shares."""
    from src.features.trackm import agronomic_class
    from src.models.phase7 import get_data
    crop = {1: ("Tomato, open field", "TOMATO_SOIL"), 2: ("Tomato, open field", "TOMATO_SOIL"),
            3: ("Tomato, pots", "TOMATO_POT"), 4: ("Zucchini", "ZUCCHINI_SOIL"), 5: ("Blueberry", "BLUEBERRY_SOIL")}
    flow = {s: ("0.4 L/min (published water volumes use 1.1)" if s == 5 else "1.1 L/min") for s in cfg["sectors"]}
    rows = []
    for s in cfg["sectors"]:
        d = get_data(cfg, s, "F1")
        y, th, ts = np.asarray(d["y"], float), cfg["thresholds"][s], pd.to_datetime(d["df"]["ts"])
        cl = agronomic_class(y, th)
        rows.append({"sector": s, "crop / substrate": crop[s][0], "soil model": crop[s][1], **th,
                     "nominal flow rate": flow[s], "rows": len(y), "from": ts.min().strftime("%Y-%m-%d %H:%M"),
                     "to": ts.max().strftime("%Y-%m-%d %H:%M"),
                     **{f"{n} (%)": 100 * float(np.mean(cl == k)) for k, n in enumerate(CLASS_NAMES)}})
    return pd.DataFrame(rows)


def t_design() -> pd.DataFrame:
    """Every configuration of the paper (algorithm, features, constraint, target, weights, selection, role)."""
    X, E = "XGBoost", "Extra Trees"
    rows = [
        (RES24, "E-res / E-res-pg", E, "F1", "yes", "y − o(t), o(t) = 24-h mean (Persist-24h)", "no", "inner MAE",
         "both", ROLE[RES24]),
        (ETM, "E / E-pg", E, "F1", "yes", "level", "no", "inner MAE", "both", ROLE[ETM]),
        (ENS, "ENS / ENS-pg", "0.5 × XGB-Eng-M + 0.5 × ET-Eng-M", "F1", "yes (both members)", "level", "no",
         "fixed weights", "both", ROLE[ENS]),
        (NAMES["A"], "A / A-pg", X, "F0", "yes", "level", "no", "inner MAE", "both", "ablation"),
        (NAMES["B"], "B / B-pg", X, "F1", "yes", "level", "no", "inner MAE", "both", "ablation; ENS member"),
        (NAMES["C"], "C", E, "F0", "no", "level", "no", "inner MAE", "grouped CV", "ablation"),
        (NAMES["D"], "D (= D-rt)", E, "F1", "no", "level", "no", "inner MAE", "grouped CV", "ablation"),
        (NAMES["F"], "F", X, "F1", "no", "level", "no", "inner MAE", "grouped CV", "ablation"),
        (NAMES["D-w"], "D-w", E, "F1", "no", "level", "class weights", "inner MAE", "grouped CV", "F1 strategy"),
        (NAMES["E-w"], "E-w", E, "F1", "yes", "level", "class weights", "inner MAE", "grouped CV", "F1 strategy"),
        (NAMES["D-f1sel"], "D-f1sel", E, "F1", "no", "level", "no", "F1-aware trial choice", "grouped CV",
         "F1 strategy"),
        (NAMES["E-f1sel"], "E-f1sel", E, "F1", "yes", "level", "no", "F1-aware trial choice", "grouped CV",
         "F1 strategy"),
        (RESL, "E-RL / E-RL-pg", E, "F1", "yes", "y − soil_moisture(t)", "no", "inner MAE", "both", ROLE[RESL]),
        (NAMES["Ridge-Base"], "Ridge-Base-ext(-pg)", "Ridge (one-hot + median impute + scale)", "F0", "no", "level",
         "no", "alpha grid 10^−3 … 10^5, inner MAE", "both", "baseline"),
        (NAMES["Ridge-Eng"], "Ridge-Eng-ext(-pg)", "Ridge (one-hot + median impute + scale)", "F1", "no", "level",
         "no", "alpha grid 10^−3 … 10^5, inner MAE", "both", "baseline"),
        (P24, "Persist-24h", "mean of the past 24 h (sm_mean_24h; soil_moisture(t) where missing)", "—",
         "no water input", "—", "—", "none", "both", ROLE[P24]),
        (PL, "Persist-Last", "soil_moisture(t)", "—", "no water input", "—", "—", "none", "both", ROLE[PL]),
    ]
    return pd.DataFrame(rows, columns=["paper name", "ID", "algorithm", "features", "monotone in planned water",
                                       "target", "weights", "selection", "protocols", "role"])


def t_main(sv: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    keep = sv[sv["protocol"].isin([P_PG, P_GR])]
    cols = [(P_PG, s) for s in ["1", "2", "4", "5", "1,2,4,5"]] + [(P_GR, s) for s in ["1", "2", "3", "4", "5", "1,2,4,5"]]
    md = [f"# Main results: purged CV (primary) and grouped CV ({OPTIMISTIC}), seeds 42–46\n",
          "Mean ± SD over 5 seeds of the fold-mean metric. Column \"S1,2,4,5\" = unweighted mean of sectors 1, 2, 4, 5. "
          f"Sector 3 is {NOT_EST}. {RES24} is the main model (defined after the step 8.1 results, then confirmed on "
          f"seeds 47–51); {ETM} is the main comparison model; {ENS} is the {ROLE[ENS]}.\n"]
    for m in ["MAE", "RMSE", "R2", "F1_macro", "Accuracy", "bias", "max_abs_err"]:
        md += [f"\n## {METRIC_LABEL[m]}\n", pivot_md(keep, m, cols, MAIN_ORDER + GROUPED_EXTRA)]
    return keep, "\n".join(md) + "\n"


def t_conf(sv: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Confirmation tables: purged seeds 47-51 (Res24, ET-Eng-M, Persist-24h) and grouped seeds 47-51."""
    pg = sv[(sv["protocol"].isin([P_PGC, P_PG])) & sv["model"].isin([RES24, ETM, P24])]
    gr = sv[(sv["protocol"] == P_GRC)]
    be = pd.read_csv(tables_dir(cfg) / "phase8_81c_beats.csv")
    be = be.assign(model=be["model"].map(NAMES), baseline=be["baseline"].map(NAMES))
    cols = [(P_PGC, s) for s in ["1", "2", "4", "5", "1,2,4,5"]]
    cols42 = [(P_PG, s) for s in ["1", "2", "4", "5", "1,2,4,5"]]
    md = ["# Confirmation on fresh seeds 47–51\n",
          f"## Purged CV, seeds 47–51 (pre-registered confirmation, P8-D24)\n",
          f"{RES24} was defined after the step 8.1 results; this run on fresh seeds confirmed it under the "
          "pre-registered rule (lower mean MAE over sectors 1, 2, 4, 5 than both comparisons, and the water check).\n",
          "\n### MAE (% VWC), seeds 47–51\n", pivot_md(pg, "MAE", cols, [RES24, ETM, P24]),
          "\n### MAE (% VWC), seeds 42–46 (same models, for comparison)\n", pivot_md(pg, "MAE", cols42, [RES24, ETM, P24]),
          "\n### F1-macro, seeds 47–51\n", pivot_md(pg, "F1_macro", cols, [RES24, ETM, P24]),
          "\n### R², seeds 47–51\n", pivot_md(pg, "R2", cols, [RES24, ETM, P24]),
          "\n### \"Beats\" (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs), seeds 47–51; reported, not "
          "used by the rule\n",
          df_to_markdown(be[["sector", "model", "baseline", "pairs better", "pairs", "lower mean MAE", "beats"]]),
          f"\n## Grouped CV ({OPTIMISTIC}), seeds 47–51\n"]
    gcols = [(P_GRC, s) for s in ["1", "2", "3", "4", "5", "1,2,4,5"]]
    gm = [ETM, ENS, NAMES["B"], NAMES["A"], P24, PL]
    for m in ["MAE", "R2", "F1_macro"]:
        md += [f"\n### {METRIC_LABEL[m]}\n", pivot_md(gr, m, gcols, gm)]
    return pg, gr, "\n".join(md) + "\n"


def paired_effects(f: pd.DataFrame) -> pd.DataFrame:
    """Seed-paired differences x − y of the fold-mean metric per (protocol, sector): mean, SD over seeds, and the
    number of seeds in which x is better."""
    sm = seed_means(f)
    eff = [("feature effect, XGB-M (XGB-Eng-M − XGB-Base-M)", NAMES["B"], NAMES["A"]),
           ("algorithm effect, monotone, F1 inputs (ET-Eng-M − XGB-Eng-M)", ETM, NAMES["B"]),
           ("total (ET-Eng-M − XGB-Base-M)", ETM, NAMES["A"]),
           ("constraint effect, ET (ET-Eng-M − ET-Eng)", ETM, NAMES["D"]),
           ("constraint effect, XGB (XGB-Eng-M − XGB-Eng)", NAMES["B"], NAMES["F"]),
           ("residual target over the 24-h mean (ET-Eng-M-Res24 − ET-Eng-M)", RES24, ETM)]
    rows = []
    for p in [P_PG, P_GR]:
        for name, x, y in eff:
            for s in sorted(sm["sector"].unique()):
                gx = sm[(sm["protocol"] == p) & (sm["model"] == x) & (sm["sector"] == s)].set_index("seed")
                gy = sm[(sm["protocol"] == p) & (sm["model"] == y) & (sm["sector"] == s)].set_index("seed")
                if gx.empty or gy.empty:
                    continue
                for m in ["MAE", "R2", "F1_macro"]:
                    d = (gx[m] - gy[m]).dropna()
                    better = (d > 0) if HIGHER_BETTER[m] else (d < 0)
                    rows.append({"protocol": p, "effect": name, "x": x, "y": y, "sector": s, "metric": m,
                                 "mean_diff": d.mean(), "sd_diff": d.std(ddof=1),
                                 "x better in seeds": f"{int(better.sum())}/{len(d)}"})
    return pd.DataFrame(rows)


def t_ablation(f: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    ab = paired_effects(f)
    md = ["# Ablation: seed-paired differences (x − y), mean ± SD over 5 seeds\n",
          "Negative MAE differences and positive F1-macro / R² differences favour x. The constraint effects exist "
          "under grouped CV only: no unconstrained model was run with the purge.\n"]
    for m in ["MAE", "F1_macro"]:
        g = ab[ab["metric"] == m].assign(v=lambda d: [f"{a:+.3f} ± {b:.3f} ({c})" for a, b, c in
                                                      zip(d["mean_diff"], d["sd_diff"], d["x better in seeds"])])
        pv = g.pivot_table(index=["protocol", "effect"], columns="sector", values="v", aggfunc="first").reset_index()
        pv.columns = [c if isinstance(c, str) else f"S{c}" for c in pv.columns]
        md += [f"\n## {METRIC_LABEL[m]} (x better in k of 5 seeds)\n", df_to_markdown(pv.fillna("—"))]
    return ab, "\n".join(md) + "\n"


W_PG, W_GR = "purged CV", "grouped CV"      # water refits: one seed each, so no seed range in the label
WATER_SOURCES = [  # (table stem, record configs, paper protocol, refit seed, identity stem)
    ("phase7_water", ["A", "B", "C", "D", "E", "F"], W_GR, 42, "phase7_water"),
    ("phase7_73_water", F1S, W_GR, 42, "phase7_73_water"),
    ("phase7_74_water", ["ENS"], W_GR, 42, "phase7_water"),
    ("phase8_res_water", ["E-res", "E-RL"], W_GR, 42, "phase8_res_water"),
    ("phase8_conf_water", ["E-res-pg", "E-pg"], W_PG, 47, "phase8_conf_water"),
    ("phase8_82_ridge_water", ["Ridge-Base-ext", "Ridge-Eng-ext", "Ridge-Base-ext-pg", "Ridge-Eng-ext-pg"], None, 42,
     "phase8_82_ridge_water"),
]


def _base_id(c: str) -> str:
    return {"Ridge-Base-ext": "Ridge-Base", "Ridge-Eng-ext": "Ridge-Eng", "Ridge-Base-ext-pg": "Ridge-Base",
            "Ridge-Eng-ext-pg": "Ridge-Eng", "E-res-pg": "E-res", "E-pg": "E"}.get(c, c)


def water_long(cfg: dict) -> pd.DataFrame:
    """Every water-response cell (config, protocol, sector, added minutes) with its refit identity status."""
    td = tables_dir(cfg)
    out = []
    for stem, cids, prot, seed, istem in WATER_SOURCES:
        b = pd.read_csv(td / f"{stem}_boxstats.csv")
        b = b[b["config"].isin(cids)]
        idf = pd.read_csv(td / f"{istem}_identity.csv")
        for c, g in b.groupby("config"):
            members = ["B", "E"] if c == "ENS" else [c]
            ii = idf[idf["config"].isin(members)]
            p = prot or (W_PG if c.endswith("-pg") else W_GR)
            out.append(g.assign(model=NAMES[_base_id(c)], protocol=p, refit_seed=seed, record_id=c,
                                refits=f"{int(ii['reproduces'].sum())}/{len(ii)}",
                                max_refit_diff=float(ii["max_abs_diff_vs_recorded"].max()),
                                refit_platform="laptop" if stem.startswith("phase8_82") else "Kaggle",
                                source=f"reports/tables/{stem}_boxstats.csv"))
    w = pd.concat(out, ignore_index=True)
    if (w["refits"].str.split("/").str[0] != w["refits"].str.split("/").str[1]).any():
        raise SystemExit("a water-response cell comes from refits that do not all reproduce their records")
    return w


def t_water(cfg: dict) -> tuple[pd.DataFrame, str]:
    w = water_long(cfg)
    cols = ["model", "protocol", "record_id", "refit_seed", "sector", "minutes", "added_litres", "median", "q1", "q3",
            "share_negative_pct", "share_zero_pct", "refits", "max_refit_diff", "refit_platform", "source"]
    w = w[cols].sort_values(["protocol", "model", "sector", "minutes"])
    s = (w.groupby(["protocol", "model", "record_id", "refit_seed", "refits", "refit_platform"])
         .agg(max_share_negative=("share_negative_pct", "max"), cells=("sector", "size")).reset_index())
    s["monotone in water"] = np.where(s["max_share_negative"] == 0, "yes (0 % negative in every cell)", "no")
    m180 = (w[w["minutes"] == 180].assign(v=lambda d: d["median"].round(3).astype(str))
            .pivot_table(index=["protocol", "model"], columns="sector", values="v", aggfunc="first"))
    m180.columns = [f"median rise +180 min, S{c}" for c in m180.columns]
    s = s.merge(m180.reset_index(), on=["protocol", "model"], how="left")
    pers = pd.DataFrame([{"protocol": "both", "model": m, "monotone in water": "no water input (response zero by "
                          "construction; not a pass)"} for m in (P24, PL)])
    s = pd.concat([s, pers], ignore_index=True)
    md = ["# Water response: predicted change in soil moisture when planned water is added\n",
          "Refits of recorded fold models from their recorded hyperparameters; a cell is used only if every refit "
          "behind it reproduces its record exactly (max |refit − record| = 0 here). Water added: +10, +30, +60, "
          "+120, +180 min × 1.1 L/min to `water_vol_to_24h`. Share negative = test rows in which more water lowers "
          "the prediction. Grouped-CV refits: seed 42; purged refits: seed 47 (ET-Eng-M-Res24, ET-Eng-M; Kaggle) "
          "and seed 42 (Ridge; laptop).\n\n",
          "The monotone constraint guarantees the direction of the response; the magnitude is not validated "
          "(see the comparison with observed post-irrigation changes).\n\n",
          df_to_markdown(s.fillna("—"))]
    return w, "\n".join(md) + "\n"


def t_water_observed(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    td = tables_dir(cfg)
    bins = pd.read_csv(td / "phase8_irrigation_bins.csv")
    cmp_ = pd.read_csv(td / "phase8_irrigation_compare.csv")
    keep = {"E-res": (RES24, W_GR, 42), "E-res-pg": (RES24, W_PG, 47), "E": (ETM, W_GR, 42), "E-pg": (ETM, W_PG, 47),
            "E-RL": (RESL, W_GR, 42)}
    cmp_ = cmp_[cmp_["config"].isin(keep)].copy()
    cmp_["model"] = cmp_["config"].map(lambda c: keep[c][0])
    cmp_["protocol"] = cmp_["config"].map(lambda c: keep[c][1])
    cmp_["refit_seed"] = cmp_["config"].map(lambda c: keep[c][2])
    b = bins.copy()
    b["observed q1 − reference"] = b["q1 dobs"] - np.where(b["reference used"], b["reference"], 0.0)
    b["observed q3 − reference"] = b["q3 dobs"] - np.where(b["reference used"], b["reference"], 0.0)
    piv = (cmp_[cmp_["config"].isin(["E-res-pg", "E-res", "E-pg", "E"])]
           .assign(col=lambda d: d["model"] + ", " + d["protocol"])
           .pivot_table(index=["sector", "minutes", "events", "observed effect"], columns="col",
                        values="predicted median (all rows)").round(3).reset_index())
    piv["observed effect"] = piv["observed effect"].round(3)
    flags = cmp_[cmp_["flag (all rows)"].fillna("").str.startswith("predicted")]
    md = ["# Predicted rise vs observed change after irrigation events (plausibility check)\n",
          "Observed effect = median change of the 144-row mean soil moisture after the events of a volume bin minus "
          "the median drift of rows without planned water (P8-D25). It is a plausibility reference, not ground "
          "truth: the observed changes are noisy, are not adjusted for the conditions under which irrigation was "
          "applied, and do not grow with volume. Predicted = median over all test rows of the refits "
          "(purged: seed 47; grouped CV: seed 42). Sector 3 has no usable reference and is not compared under the "
          "purge.\n\n", df_to_markdown(piv.fillna("—")),
          "\n\n## Predicted > 2 × observed (flags of P8-D25, all rows)\n\n",
          df_to_markdown(flags[["model", "protocol", "sector", "minutes", "events", "observed effect",
                                "predicted median (all rows)", "ratio (all rows)"]].round(3))]
    return cmp_, b, "\n".join(md) + "\n"


def t_purged_vs_grouped(sv: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, str]:
    models = [RES24, ETM, ENS, NAMES["B"], NAMES["A"], NAMES["Ridge-Eng"], NAMES["Ridge-Base"], RESL, P24, PL]
    a = sv[(sv["metric"] == "MAE") & sv["protocol"].isin([P_PG, P_GR]) & sv["model"].isin(models)
           & sv["sector"].isin(["1", "2", "4", "5", "1,2,4,5"])]
    pv = a.pivot_table(index=["model", "sector"], columns="protocol", values="mean").reset_index()
    pv["rise under the purge (%)"] = 100 * (pv[P_PG] / pv[P_GR] - 1)
    pv["model"] = pd.Categorical(pv["model"], models, ordered=True)
    pv = pv.sort_values(["model", "sector"], key=lambda c: c.str.len() * 10 + c.str[0].astype(int) if c.name == "sector" else c)
    msg = pd.read_csv(tables_dir(cfg) / "phase8_81b_messages.csv")
    kept = msg.loc[msg["quantity"].str.startswith("purged runs: share of the outer training rows"), "value"].iloc[0]
    md = ["# Purged vs grouped CV: MAE (% VWC), seeds 42–46, sectors 1, 2, 4, 5\n",
          f"Share of the outer training rows kept after the purge: {kept} % (mean [min, max] over purged tasks). "
          "Part of every rise may therefore come from less training data. The residual models lose the same share "
          "of training rows but their error rises much less, which suggests (it does not prove) that most of "
          "ET-Eng-M's rise comes from leakage rather than from less training data. Persistence has no training step, "
          f"so its MAE is the same under both protocols. {RESL} is exploratory.\n\n",
          df_to_markdown(pv.round(3).rename(columns={P_PG: "MAE purged", P_GR: "MAE grouped"}))]
    return pv, "\n".join(md) + "\n"


def per_class(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Per-class F1, pooled confusion, class counts per fold and the rare-class training rows (purged, seeds 42-46)
    for ET-Eng-M-Res24 (E-res-pg) and ET-Eng-M (E-pg), from the records (P8-D30)."""
    from sklearn.metrics import f1_score

    from src.evaluation.phase7_store import read_all
    from src.evaluation.phase8_confirm import purged_train_rows
    from src.features.trackm import agronomic_class
    from src.models.phase7 import get_data
    seeds = cfg["phase7"]["seeds"]
    recs = [r for r in read_all(cfg, ["E-res-pg", "E-pg"]) if r["seed"] in seeds]
    n_exp = 2 * len(cfg["phase8"]["pg_sectors"]) * len(seeds) * len(cfg["phase7"]["folds"])
    if len(recs) != n_exp:
        raise SystemExit(f"per class: {len(recs)} records, expected {n_exp}")
    data = {s: get_data(cfg, s, "F1") for s in cfg["phase8"]["pg_sectors"]}
    f1rows, conf, counts, rare = [], {}, [], []
    for r in recs:
        s, mdl = r["sector"], NAMES[_base_id(r["config"])]
        th = cfg["thresholds"][s]
        te = np.asarray(r["te"], int)
        ct = agronomic_class(np.asarray(data[s]["y"], float)[te], th)
        cp = agronomic_class(np.asarray(r["p"], float), th)
        lab = np.union1d(ct, cp)
        prim = f1_score(ct, cp, average="macro", labels=lab, zero_division=0)
        if abs(prim - r["F1_macro"]) > 1e-12:
            raise SystemExit(f"{r['key']}: recomputed F1-macro {prim} != recorded {r['F1_macro']}")
        for c, v in zip(lab, f1_score(ct, cp, average=None, labels=lab, zero_division=0)):
            f1rows.append({"model": mdl, "sector": s, "seed": r["seed"], "fold": r["fold"], "class": CLASS_NAMES[c],
                           "f1": v, "support": int((ct == c).sum()), "predicted": int((cp == c).sum())})
        M = conf.setdefault((mdl, s), np.zeros((5, 5), int))
        np.add.at(M, (ct, cp), 1)
        if mdl == RES24:
            y = np.asarray(data[s]["y"], float)
            tr, te2 = purged_train_rows(cfg, data[s], r["seed"], r["fold"])
            assert np.array_equal(te2, te)
            ctr = agronomic_class(y[tr], th)
            counts.append({"sector": s, "seed": r["seed"], "fold": r["fold"], "test rows": len(te),
                           **{n: int((ct == k).sum()) for k, n in enumerate(CLASS_NAMES)}})
            for k in np.unique(ct):
                rare.append({"sector": s, "seed": r["seed"], "fold": r["fold"], "class": CLASS_NAMES[k],
                             "class rows in test fold": int((ct == k).sum()),
                             "class rows in purged training rows": int((ctr == k).sum()),
                             "purged training rows": len(tr)})
    fd = pd.DataFrame(f1rows)
    pc = (fd.groupby(["model", "sector", "seed", "class"])[["f1", "support"]].mean()
          .groupby(["model", "sector", "class"]).agg(f1_mean=("f1", "mean"), f1_sd=("f1", "std"),
                                                     support_per_fold=("support", "mean"),
                                                     seeds_with_class=("f1", "size")).reset_index())
    cm = []
    for (mdl, s), M in conf.items():
        for a in range(5):
            for b in range(5):
                cm.append({"model": mdl, "sector": s, "true": CLASS_NAMES[a], "pred": CLASS_NAMES[b],
                           "count": int(M[a, b]), "row share": M[a, b] / M[a].sum() if M[a].sum() else np.nan})
    rc = pd.DataFrame(rare)
    f1k = fd[fd["model"].isin([RES24, ETM])].pivot_table(index=["sector", "seed", "fold", "class"], columns="model",
                                                        values="f1").reset_index()
    rc = rc.merge(f1k.rename(columns={RES24: f"F1 of the class, {RES24}", ETM: f"F1 of the class, {ETM}"}),
                  on=["sector", "seed", "fold", "class"], how="left")
    return pc, pd.DataFrame(cm), pd.DataFrame(counts), rc


def t_per_class(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, str]:
    pc, cm, counts, rc = per_class(cfg)
    zero = rc[rc["class rows in purged training rows"] == 0]
    pv = pc.assign(v=[f"{a:.3f}" for a in pc["f1_mean"]]).pivot_table(index=["sector", "class"], columns="model",
                                                                     values="v", aggfunc="first").reset_index()
    sup = pc[pc["model"] == RES24][["sector", "class", "support_per_fold"]].round(1)
    pv = pv.merge(sup, on=["sector", "class"])
    pv["class"] = pd.Categorical(pv["class"], CLASS_NAMES, ordered=True)
    pv = pv.sort_values(["sector", "class"])
    md = ["# Per-class F1 under the purged CV (seeds 42–46, sectors 1, 2, 4, 5)\n",
          "F1 per class: fold value, mean over folds where the class is a label, then mean over seeds. Classes come "
          "from the sector thresholds of the dataset (left-closed intervals).\n\n", df_to_markdown(pv),
          f"\n\n## Rare classes: test folds whose class has no rows in the purged training rows ({len(zero)} "
          "sector–seed–fold–class cases)\n\n",
          df_to_markdown(zero.round(3)) if len(zero) else "None.\n"]
    return pc, cm, counts, rc, "\n".join(md) + "\n"


def t_baselines(cfg: dict) -> tuple[pd.DataFrame, str]:
    td = tables_dir(cfg)
    b = pd.read_csv(td / "phase8_81b_beats.csv")
    c = pd.read_csv(td / "phase8_81c_beats.csv").assign(comparison="model vs baseline")
    b = pd.concat([b, c], ignore_index=True)
    b = b[b["baseline"].isin(["Persist-24h", "Persist-Last", "Ridge-Base", "Ridge-Eng", "E", "E-res"])
          & ~b["model"].str.contains("13-value")]
    b = b.assign(model=b["model"].map(NAMES), baseline=b["baseline"].map(NAMES), protocol=b["protocol"].map(PROT))
    s = (b[b["baseline"] == P24].groupby(["protocol", "model"])
         .apply(lambda g: ", ".join(f"S{x}" for x in g.loc[g["beats"], "sector"]) or "none", include_groups=False)
         .rename("sectors where the model beats Persist-24h").reset_index())
    md = ["# Baselines: the \"beats\" rule (lower mean MAE and better in ≥ 20 of 25 seed–fold pairs)\n\n",
          df_to_markdown(s), "\n\nFull pairwise table: `baselines_beats.csv`.\n"]
    return b, "\n".join(md)


def t_exploratory(sv: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    m = [RESL, RES24, ETM, P24]
    a = sv[sv["model"].isin(m) & sv["protocol"].isin([P_PG, P_GR])]
    cols = [(P_PG, s) for s in ["1", "2", "4", "5", "1,2,4,5"]] + [(P_GR, s) for s in ["1", "2", "3", "4", "5"]]
    md = [f"# Exploratory: {RESL} (residual over the last reading), seeds 42–46\n",
          f"{RESL} was proposed after the step 8.1 results together with {RES24}; unlike {RES24} it was **not "
          "confirmed on fresh seeds** (no seeds 47–51 run).\n"]
    for k in ["MAE", "R2", "F1_macro"]:
        md += [f"\n## {METRIC_LABEL[k]}\n", pivot_md(a, k, cols, m)]
    return a, "\n".join(md) + "\n"


def shap_sources(cfg: dict, spec: str) -> dict[str, str]:
    """``spec`` = "laptop" (every configuration) or "E-res-pg=laptop,E-pg=kaggle" (per configuration, P8-D29)."""
    cids = cfg["phase8"]["paper"]["shap_configs"]
    if "=" not in spec:
        return {c: spec for c in cids}
    out = dict(x.split("=") for x in spec.split(","))
    if sorted(out) != sorted(cids):
        raise SystemExit(f"--shap-tag must name every SHAP configuration {cids}")
    return out


def t_shap(cfg: dict, spec: str) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    td = tables_dir(cfg)
    src = shap_sources(cfg, spec)
    ident = pd.concat([pd.read_csv(td / f"phase8_82_shap_identity_{t}.csv").query("config == @c").assign(platform=t)
                       for c, t in src.items()], ignore_index=True)
    want = len(cfg["phase8"]["pg_sectors"]) * len(cfg["phase7"]["folds"])
    bad = ident[~ident["reproduces"]]
    if len(bad) or (ident.groupby("config").size() != want).any():
        raise SystemExit(f"SHAP {src}: {len(bad)} refits do not reproduce their records, or refits are missing; "
                         "not usable (P8-D29)")
    v = pd.concat([pd.read_csv(td / f"phase8_82_shap_{t}.csv").query("config == @c") for c, t in src.items()],
                  ignore_index=True)
    v["model"] = v["config"].map(lambda c: NAMES[_base_id(c)])
    ps = v.groupby(["model", "sector", "feature"])["mean_abs_shap"].mean().reset_index()
    ov = ps.groupby(["model", "feature"])["mean_abs_shap"].mean().rename("mean_abs_shap").reset_index()
    ov["sector"] = "1,2,4,5"
    out = pd.concat([ps.assign(sector=ps["sector"].astype(str)), ov], ignore_index=True)
    out["rank"] = out.groupby(["model", "sector"])["mean_abs_shap"].rank(ascending=False, method="first").astype(int)
    top = out[(out["sector"] == "1,2,4,5") & (out["rank"] <= 10)].sort_values(["model", "rank"])
    md = ["# Global SHAP importance (purged CV, seed 42 fold models; mean |SHAP|, % VWC)\n",
          f"Refits: {len(ident)} fold models, all reproduce their records exactly (max |refit − record| = "
          f"{ident['max_abs_diff_vs_recorded'].max():.1e}); platform per configuration: "
          f"{', '.join(f'{NAMES[_base_id(c)]} {t}' for c, t in src.items())}. For {RES24} the explained output is "
          "the tree part (the residual over the 24-h mean o(t)); o(t) itself is not attributed.\n\n",
          df_to_markdown(top[["model", "rank", "feature", "mean_abs_shap"]].round(4))]
    return out, ident, "\n".join(md) + "\n"


# ---------------------------------------------------------------------------------------------- run
def write(d: Path, name: str, df: pd.DataFrame | None, md: str | None = None) -> None:
    if df is not None:
        df.to_csv(d / f"{name}.csv", index=False)
    if md is not None:
        (d / f"{name}.md").write_text(md, encoding="utf-8")


def run(cfg: dict, shap_tag: str) -> dict:
    d = paper_dir(cfg)
    f = fold_metrics(cfg)
    sv = summary(f)
    f.to_csv(d / "fold_metrics_all.csv", index=False)
    write(d, "summary_all", sv)
    ds = t_dataset(cfg)
    write(d, "dataset_overview", ds, "# Dataset overview (published preprocessed files)\n\n" + df_to_markdown(ds.round(2))
          + "\n\nSource: the dataset's README (sector configuration, thresholds, flow rates) and the published "
          "preprocessed files (rows, period, target classes). Mendeley Data, DOI 10.17632/c837v6p8ph, CC BY 4.0.\n")
    de = t_design()
    write(d, "experimental_design", de, "# Experimental design\n\n" + df_to_markdown(de) +
          "\n\nAll models: per sector; 5 outer folds (3-day groups, stratified on the target class), 3 inner folds, "
          "30 Optuna TPE trials on the mean inner MAE; seeds 42–46 (47–51 for confirmation). Purged CV: 143 rows "
          "removed on each side of every test block, in the outer and the inner training folds.\n")
    write(d, "main_results", *t_main(sv))
    pg, gr, md = t_conf(sv, cfg)
    write(d, "confirmation_seeds_47_51", pd.concat([pg, gr], ignore_index=True), md)
    write(d, "ablation_effects", *t_ablation(f))
    write(d, "water_response", *t_water(cfg))
    cmp_, b, md = t_water_observed(cfg)
    write(d, "water_response_vs_observed", cmp_, md)
    write(d, "observed_irrigation_bins", b)
    write(d, "purged_vs_grouped", *t_purged_vs_grouped(sv, cfg))
    pc, cm, counts, rc, md = t_per_class(cfg)
    write(d, "per_class_f1", pc, md)
    write(d, "confusion_purged", cm)
    write(d, "class_counts_per_fold", counts)
    write(d, "rare_class_training_rows", rc)
    write(d, "baselines_beats", *t_baselines(cfg))
    write(d, "exploratory_res_last", *t_exploratory(sv))
    sh, ident, md = t_shap(cfg, shap_tag)
    write(d, "shap_importance", sh, md)
    write(d, "shap_refit_identity", ident)
    return {"summary": sv, "folds": f}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    ap.add_argument("--shap-tag", default="laptop", help="which SHAP refit table to use (laptop / kaggle; P8-D29)")
    a = ap.parse_args(argv)
    run(load_config(a.config), a.shap_tag)
    print("paper tables written to", PROJECT_ROOT / load_config(a.config)["phase8"]["paper"]["out_dir"])


if __name__ == "__main__":
    main()
