"""Phase 8 step 8.1 tables: baselines vs the Phase 7 models (reports/PHASE8_PLAN.md §2).

Reads the Phase 8 baseline records and every Phase 7 record file; recomputes ENS (0.5 B + 0.5 E) and ENS-pg with
the record metric code (``phase7_confirm75.fold_rows``). Trains nothing and edits no record.

    python -m src.evaluation.phase8_baselines

Outputs (reports/tables/):
- phase8_fold_metrics.csv          every metric per (protocol, configuration, sector, seed, fold)
- phase8_baselines_metrics.csv/.md every metric of every baseline per sector, mean ± SD over seeds; Persist-24h
                                   fallback rows per sector
- phase8_skill.csv                 skill = 1 − MAE / MAE(Persist-Last) per sector (sector means over seeds)
- phase8_beats.csv                 model × baseline × sector: mean MAE of each, k of 25 pairs, beats (pre-registered)
- phase8_beats_summary.csv         sectors beaten per (protocol, model, baseline)
- phase8_ridge_alpha.csv           chosen alpha per (configuration, sector) and any imputer-dropped column
- phase8_persist_check.csv         Persist-Last vs the Phase 4 L0 persistence records (consistency check only)
- phase8_clocktime_summary.md      the Track M clock-time experiment (REPORT.md §6), numbers from its tables
- phase8_81.md                     all of the above in one readable file
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase7_analysis import ALL_METRICS
from src.evaluation.phase7_confirm75 import fold_rows, seed_units
from src.evaluation.phase7_store import read_all
from src.models import phase4
from src.models.phase7 import read_records
from src.models.phase8_baselines import record_path
from src.utils import load_config

UNPURGED, PURGED, CONFIRM = "unpurged, seeds 42–46", "purged, seeds 42–46", "confirmation, seeds 47–51"
PERSIST = ["Persist-Last", "Persist-24h"]
RIDGE = ["Ridge-Base", "Ridge-Eng"]
MODELS_UN = ["A", "B", "C", "D", "E", "F", "ENS"]
MODELS_PG = ["A", "B", "E", "ENS"]
MODELS_CONF = ["A", "B", "E", "ENS"]


# ============================================================================================ fold rows
def baseline_rows(cfg: dict) -> pd.DataFrame:
    """Fold rows of every baseline record, with the protocol label; Ridge-*-pg are renamed to Ridge-* (purged)."""
    P = cfg["phase7"]
    rows = []
    for run in cfg["phase8"]["record_files"]:
        recs, bad = read_records(record_path(cfg, run))
        if bad:
            raise SystemExit(f"{run}: {bad} unreadable lines")
        for r in recs:
            base = {"config": r["config"].removesuffix("-pg"), "sector": r["sector"], "seed": r["seed"],
                    "fold": r["fold"], **{m: r[m] for m in ALL_METRICS},
                    "fallback_rows": r.get("fallback_rows"), "alpha": r.get("alpha"),
                    "dropped_columns": ";".join(r.get("dropped_columns") or [])}
            if r["config"].endswith("-pg"):
                rows.append(base | {"protocol": PURGED})
            elif r["seed"] in P["seeds"]:
                rows.append(base | {"protocol": UNPURGED})
                if r["kind"] == "persist" and r["sector"] in cfg["phase8"]["pg_sectors"]:
                    rows.append(base | {"protocol": PURGED})          # no training: identical under the purge
            else:
                rows.append(base | {"protocol": CONFIRM})
    return pd.DataFrame(rows)


def model_rows(cfg: dict) -> pd.DataFrame:
    """Fold rows of the Phase 7 models from their records; ENS and ENS-pg recomputed (P8-D12)."""
    P = cfg["phase7"]
    sectors, pg = list(cfg["sectors"]), cfg["phase8"]["pg_sectors"]
    recs = read_all(cfg, ["A", "B", "C", "D", "E", "F", "A-pg", "B-pg", "E-pg"])
    un = fold_rows(cfg, [r for r in recs if r["seed"] in P["seeds"] and not r["config"].endswith("-pg")],
                   ["A", "B", "C", "D", "E", "F"], ("ENS", "B", "E"), P["seeds"], sectors)
    conf = fold_rows(cfg, [r for r in recs if r["seed"] in P["confirm_seeds"]],
                     ["A", "B", "E"], ("ENS", "B", "E"), P["confirm_seeds"], sectors)
    pgr = fold_rows(cfg, [r for r in recs if r["config"].endswith("-pg")],
                    ["A-pg", "B-pg", "E-pg"], ("ENS-pg", "B-pg", "E-pg"), P["seeds"], pg)
    pgr["config"] = pgr["config"].str.removesuffix("-pg")
    return pd.concat([un.assign(protocol=UNPURGED), conf.assign(protocol=CONFIRM), pgr.assign(protocol=PURGED)],
                     ignore_index=True)


# ============================================================================================ tables
def sector_means(f: pd.DataFrame) -> pd.DataFrame:
    """Seed means of the fold means, then mean and SD over seeds, per (protocol, config, sector, metric)."""
    u = f.groupby(["protocol", "config", "sector", "seed"])[ALL_METRICS].mean().reset_index()
    g = u.groupby(["protocol", "config", "sector"])[ALL_METRICS]
    m, s = g.mean().stack().rename("mean"), g.std(ddof=1).stack().rename("sd")
    out = pd.concat([m, s], axis=1).reset_index()
    return out.rename(columns={out.columns[3]: "metric"})


def skill_table(sm: pd.DataFrame) -> pd.DataFrame:
    mae = sm[sm["metric"] == "MAE"].pivot_table(index=["protocol", "sector"], columns="config", values="mean")
    rows = []
    for (proto, s), r in mae.iterrows():
        ref = r["Persist-Last"]
        for c, v in r.items():
            if c != "Persist-Last" and np.isfinite(v):
                rows.append({"protocol": proto, "sector": s, "config": c, "MAE": v, "MAE Persist-Last": ref,
                             "skill": 1.0 - v / ref})
    return pd.DataFrame(rows)


def beats_table(f: pd.DataFrame, cfg: dict,
                plan: dict[str, tuple[list[str], list[str]]] | None = None) -> pd.DataFrame:
    """Pre-registered rule: lower mean MAE AND lower fold MAE in >= beats_min_pairs of the seed-fold pairs.
    ``plan``: protocol -> (models, baselines); default = the step 8.1 plan (step 8.1b passes its own)."""
    need = cfg["phase8"]["beats_min_pairs"]
    plan = plan or {UNPURGED: (MODELS_UN, PERSIST + RIDGE), PURGED: (MODELS_PG, PERSIST + RIDGE),
                    CONFIRM: (MODELS_CONF, PERSIST)}
    rows = []
    for proto, (models, bases) in plan.items():
        g = f[f["protocol"] == proto]
        for s in sorted(g["sector"].unique()):
            gs = g[g["sector"] == s]
            for x in models:
                fx = gs[gs["config"] == x].set_index(["seed", "fold"])["MAE"]
                for b in bases:
                    fb = gs[gs["config"] == b].set_index(["seed", "fold"])["MAE"]
                    j = pd.concat([fx.rename("x"), fb.rename("b")], axis=1, join="inner")
                    if len(j) != len(fx) or len(j) != len(fb) or len(j) == 0:
                        raise SystemExit(f"{proto} S{s} {x} vs {b}: unmatched seed-fold pairs")
                    mx = j["x"].groupby(level="seed").mean().mean()
                    mb = j["b"].groupby(level="seed").mean().mean()
                    k = int((j["x"] < j["b"]).sum())
                    rows.append({"protocol": proto, "sector": s, "model": x, "baseline": b, "MAE model": mx,
                                 "MAE baseline": mb, "pairs better": k, "pairs": len(j),
                                 "lower mean MAE": bool(mx < mb), f"better in >= {need}": bool(k >= need),
                                 "beats": bool(mx < mb and k >= need)})
    return pd.DataFrame(rows)


def persist_check(cfg: dict, f: pd.DataFrame) -> pd.DataFrame:
    """Persist-Last (seeds 42-46) vs the Phase 4 L0 persistence task records, per fold (consistency only)."""
    t = phase4.read_tasks(cfg, "L0")
    p4 = t[t["algo"] == "persistence"].set_index(["sector", "seed", "fold"])
    p8 = f[(f["protocol"] == UNPURGED) & (f["config"] == "Persist-Last")].set_index(["sector", "seed", "fold"])
    j = p8[ALL_METRICS].join(p4[ALL_METRICS], rsuffix="_p4", how="outer")
    out = {"compared folds": int(j.dropna(subset=["MAE", "MAE_p4"]).shape[0]), "Phase 8 folds": len(p8),
           "Phase 4 folds": len(p4)}
    for m in ALL_METRICS:
        out[f"max |Δ {m}|"] = float(np.nanmax(np.abs(j[m] - j[f"{m}_p4"])))
    return pd.DataFrame([out])


def clocktime_summary(cfg: dict) -> str:
    """REPORT.md §6 (Track M: true clock-time 24-h target, chronological option-C split, held-out test sets);
    every number copied from phase3_comparisons.csv and phase3_metrics_by_sector.csv."""
    td = cfg["paths"]["tables_dir"]
    c = pd.read_csv(td / "phase3_comparisons.csv")
    ms = pd.read_csv(td / "phase3_metrics_by_sector.csv")
    sel = c[(c["y"] == "M5") & c["x"].isin(["M1", "M3", "M6"])][
        ["x", "test_set", "MAE_x_mean", "MAE_y_mean", "MAE_diff", "ci95_lo", "ci95_hi", "wilcoxon_p",
         "sectors_won_by_x", "per_sector_diff", "result"]].rename(columns={"MAE_y_mean": "MAE persistence (M5)"})
    names = ms.drop_duplicates("model_id").set_index("model_id")["model"].to_dict()
    sel.insert(1, "model", sel["x"].map(names))
    per = ms[(ms["test_set"] == "test") & ms["model_id"].isin(["M1", "M5"])].pivot_table(
        index="sector", columns="model_id", values="MAE").rename(columns={"M1": "MAE M1 (winner)", "M5": "MAE persistence"})
    return ("# The earlier clock-time experiment (Track M; REPORT.md §6) — from existing records only\n\n"
            "Setup: the true clock-time 24-h target, the chronological option-C split (70/15/15 within each sector's "
            "irrigation season, 24-h gaps), one held-out in-season test set and one dry-down test set, every model "
            "evaluated once on the test sets (R-28 … R-32). Source tables: `phase3_comparisons.csv`, "
            "`phase3_metrics_by_sector.csv`. Not cited as §11: §11 is the Track R study (P8-D15).\n\n"
            "## Models vs persistence (M5) on the test sets (MAE difference = model − persistence, % VWC; "
            "moving-block bootstrap 95 % CI; Wilcoxon signed-rank on per-sector errors)\n\n"
            + df_to_markdown(sel.round(4)) +
            "\n\n## In-season test MAE per sector (% VWC)\n\n" + df_to_markdown(per.round(4).reset_index()) +
            "\n\n**Reading:** with the clock-time target and the chronological split, the winner (M1) is not "
            "distinguishable from persistence on the in-season test set, and every model is worse than persistence "
            "on the dry-down set. This is the main limitation of the cross-validated results of Phases 7 and 8.\n")


def ridge_alpha(f: pd.DataFrame) -> pd.DataFrame:
    r = f[f["config"].isin(RIDGE)]
    g = r.groupby(["protocol", "config", "sector"])
    out = g["alpha"].agg(lambda a: "; ".join(f"{k:g}×{v}" for k, v in sorted(a.value_counts().items()))).rename(
        "alpha (value×tasks)").to_frame()
    out["dropped columns"] = g["dropped_columns"].agg(lambda d: ";".join(sorted({x for x in d if x})) or "none")
    return out.reset_index()


def fallback_table(f: pd.DataFrame) -> pd.DataFrame:
    p = f[(f["config"] == "Persist-24h") & (f["protocol"] != PURGED)]
    per_seed = p.groupby(["protocol", "sector", "seed"])["fallback_rows"].sum()
    return per_seed.groupby(["protocol", "sector"]).agg(["min", "max"]).rename(
        columns={"min": "fallback rows (min over seeds)", "max": "fallback rows (max over seeds)"}).reset_index()


# ============================================================================================ main
def run(cfg: dict) -> None:
    td = cfg["paths"]["tables_dir"]
    fb, fm = baseline_rows(cfg), model_rows(cfg)
    f = pd.concat([fm, fb[["protocol", "config", "sector", "seed", "fold", *ALL_METRICS]]], ignore_index=True)
    f.to_csv(td / "phase8_fold_metrics.csv", index=False)
    sm = sector_means(f)
    bm = sm[sm["config"].isin(PERSIST + RIDGE)]
    bm.to_csv(td / "phase8_baselines_metrics.csv", index=False)
    fbk = fallback_table(fb)
    sk = skill_table(sm)
    sk.to_csv(td / "phase8_skill.csv", index=False)
    be = beats_table(f, cfg)
    be.to_csv(td / "phase8_beats.csv", index=False)
    summ = be.groupby(["protocol", "model", "baseline"]).agg(
        sectors=("sector", "size"), beaten=("beats", "sum"),
        not_beaten=("sector", lambda s: ", ".join(str(x) for x in s[~be.loc[s.index, "beats"]]) or "—")).reset_index()
    summ.to_csv(td / "phase8_beats_summary.csv", index=False)
    ra = ridge_alpha(fb)
    ra.to_csv(td / "phase8_ridge_alpha.csv", index=False)
    pc = persist_check(cfg, f)
    pc.to_csv(td / "phase8_persist_check.csv", index=False)
    ct = clocktime_summary(cfg)
    (td / "phase8_clocktime_summary.md").write_text(ct, encoding="utf-8")

    cell = bm.assign(v=bm.apply(lambda r: f"{r['mean']:.4g} ± {r['sd']:.2g}", axis=1))
    wide = cell.pivot_table(index=["protocol", "config", "metric"], columns="sector", values="v", aggfunc="first")
    md = ["# Step 8.1: baselines (PHASE8_PLAN §2, amendments §1a)\n",
          "Recorded predictions only. Models: A–F, ENS = 0.5 B + 0.5 E (Phase 7 IDs; paper names in 8.2). "
          "Purged = 143-row purge, outer and inner, sectors 1, 2, 4, 5. Persistence has no training, so its purged "
          "numbers are its seeds 42–46 numbers.\n",
          "## Baselines: every metric per sector (mean ± SD over seeds)\n", df_to_markdown(wide.reset_index()),
          "\n## Persist-24h fallback rows (sm_mean_24h missing → soil_moisture(t)), summed over the 5 test folds of a seed\n",
          df_to_markdown(fbk),
          "\n## MAE skill against Persist-Last (1 − MAE / MAE Persist-Last; sector means over seeds)\n",
          df_to_markdown(sk.pivot_table(index=["protocol", "config"], columns="sector", values="skill").round(3).reset_index()),
          "\n## Beats (lower mean MAE AND better in ≥ 20 of 25 seed–fold pairs): sectors beaten\n",
          df_to_markdown(summ),
          "\n## Beats, per sector (k = seed–fold pairs where the model's fold MAE is lower)\n",
          df_to_markdown(be.assign(**{"MAE model": be["MAE model"].round(4), "MAE baseline": be["MAE baseline"].round(4)})),
          "\n## Ridge: chosen alpha and dropped columns\n", df_to_markdown(ra),
          "\n## Persist-Last vs the Phase 4 L0 persistence records (consistency check)\n", df_to_markdown(pc),
          "\n" + ct]
    (td / "phase8_81.md").write_text("\n".join(md), encoding="utf-8")
    print(df_to_markdown(summ))
    print(df_to_markdown(pc))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    a = ap.parse_args(argv)
    run(load_config(a.config))


if __name__ == "__main__":
    main()
