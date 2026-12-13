"""Phase 8: amendment a (extended Ridge grid, P8-D18) and EXPLORATORY step 8.1b (ET-Eng-M arms R24 and RL,
P8-D19, P8-D23).

Reads the Phase 8 baseline records, every Phase 7 record file (including ``res``, the step 8.1b records) and the
step 8.1b water-check files; trains nothing and edits no record. Written before any 8.1b result was read.

    python -m src.evaluation.phase8_81b

Naming in these tables: from P8-D18 on, "Ridge-Base" / "Ridge-Eng" are the EXTENDED-grid runs (alpha 1e-3 … 1e5);
the step 8.1 runs (1e-3 … 1e3) are "Ridge-Base (13-value grid)" / "Ridge-Eng (13-value grid)". E-res is the
arm R24 (residual over the 24-h mean) and E-RL arm RL (y − soil_moisture(t)); both exploratory. Under the purge
E-res / E-RL mean E-res-pg / E-RL-pg, as E means E-pg.

Outputs (reports/tables/):
- phase8_81b_fold_metrics.csv     every metric per (protocol, configuration, sector, seed, fold)
- phase8_81b_metrics.csv          every metric per (protocol, configuration, sector), mean and SD over seeds
- phase8_81b_ridge_grids.csv      13-value vs extended grid: MAE, F1-macro, edge choices, per sector and protocol
- phase8_81b_beats.csv / _summary every model vs the baselines (extended Ridge), each arm vs E both ways,
                                  Persist-24h vs every model; pre-registered rule of step 8.1
- phase8_81b_skill.csv            skill against Persist-Last
- phase8_81b_water.csv            water check of both arms (seed-42 refits) next to E (step 7.2)
- phase8_81b_messages.csv         numbers behind the six key messages of the 8.2 framing (P8-D17)
- phase8_81b.md                   all of the above, readable
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase7_analysis import ALL_METRICS
from src.evaluation.phase7_confirm75 import fold_rows
from src.evaluation.phase7_store import read_all
from src.evaluation.phase8_baselines import (CONFIRM, MODELS_CONF, MODELS_PG, MODELS_UN, PERSIST, PURGED, RIDGE,
                                             UNPURGED, baseline_rows, beats_table, model_rows, sector_means,
                                             skill_table)
from src.utils import load_config

RES = "E-res"                     # arm R24
RL = "E-RL"                       # arm RL
ARMS = [RES, RL]
OLD = {"Ridge-Base": "Ridge-Base (13-value grid)", "Ridge-Eng": "Ridge-Eng (13-value grid)"}
EXT = {"Ridge-Base-ext": "Ridge-Base", "Ridge-Eng-ext": "Ridge-Eng"}
LABEL = "EXPLORATORY (step 8.1b, proposed after the step 8.1 results; P8-D19, P8-D23)"


# ============================================================================================ rows
def res_rows(cfg: dict) -> pd.DataFrame:
    """Fold rows of both arms (seeds 42-46, all sectors) and their -pg runs (sectors 1, 2, 4, 5), from the records."""
    P = cfg["phase7"]
    recs = read_all(cfg, ARMS + [a + "-pg" for a in ARMS])
    un = fold_rows(cfg, [r for r in recs if r["config"] in ARMS], ARMS, None, P["seeds"], list(cfg["sectors"]))
    pg = fold_rows(cfg, [r for r in recs if r["config"].endswith("-pg")], [a + "-pg" for a in ARMS], None,
                   P["seeds"], cfg["phase8"]["pg_sectors"])
    pg["config"] = pg["config"].str.removesuffix("-pg")
    return pd.concat([un.assign(protocol=UNPURGED), pg.assign(protocol=PURGED)], ignore_index=True)


def all_rows(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(fold rows of every model and baseline with the P8-D18 names, the raw baseline rows)."""
    fb = baseline_rows(cfg)
    f = pd.concat([model_rows(cfg), res_rows(cfg), fb[["protocol", "config", "sector", "seed", "fold", *ALL_METRICS]]],
                  ignore_index=True)
    names = OLD | EXT
    f["config"] = f["config"].map(lambda c: names.get(c, c))
    fb = fb.assign(config=fb["config"].map(lambda c: names.get(c, c)))
    return f, fb


# ============================================================================================ tables
def ridge_grids(fb: pd.DataFrame) -> pd.DataFrame:
    """13-value vs extended grid per (protocol, Ridge baseline, sector): mean MAE and F1-macro over seeds, pairs
    where the extended grid is better, and how often each grid chose an edge value."""
    rows = []
    for proto in (UNPURGED, PURGED):
        for r in RIDGE:
            for s in sorted(fb.loc[(fb["protocol"] == proto) & (fb["config"] == r), "sector"].unique()):
                a = fb[(fb["protocol"] == proto) & (fb["config"] == OLD[r]) & (fb["sector"] == s)].set_index(["seed", "fold"])
                b = fb[(fb["protocol"] == proto) & (fb["config"] == r) & (fb["sector"] == s)].set_index(["seed", "fold"])
                if len(a) != len(b) or set(a.index) != set(b.index):
                    raise SystemExit(f"{proto} {r} S{s}: the two grids have different tasks")
                b = b.loc[a.index]
                rows.append({"protocol": proto, "baseline": r, "sector": s,
                             "MAE 13-value grid": a["MAE"].groupby(level="seed").mean().mean(),
                             "MAE extended grid": b["MAE"].groupby(level="seed").mean().mean(),
                             "F1-macro 13-value grid": a["F1_macro"].groupby(level="seed").mean().mean(),
                             "F1-macro extended grid": b["F1_macro"].groupby(level="seed").mean().mean(),
                             "pairs extended better": int((b["MAE"] < a["MAE"] - 1e-12).sum()),
                             "pairs equal": int((np.abs(b["MAE"] - a["MAE"]) <= 1e-12).sum()), "pairs": len(a),
                             "13-value: alpha = 1e3 (upper edge)": int(np.isclose(a["alpha"], 1e3).sum()),
                             "13-value: alpha = 1e-3 (lower edge)": int(np.isclose(a["alpha"], 1e-3).sum()),
                             "extended: alpha > 1e3": int((b["alpha"] > 1e3 * (1 + 1e-9)).sum()),
                             "extended: alpha = 1e5 (upper edge)": int(np.isclose(b["alpha"], 1e5).sum()),
                             "extended: alpha = 1e-3 (lower edge)": int(np.isclose(b["alpha"], 1e-3).sum())})
    out = pd.DataFrame(rows)
    out.insert(5, "MAE change (extended − 13-value)", out["MAE extended grid"] - out["MAE 13-value grid"])
    return out


def beats_all(f: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """The step 8.1 rule with the extended Ridge baselines, both arms included; each arm vs E both ways;
    Persist-24h vs every model (purged, and unpurged for the arms)."""
    bases = PERSIST + RIDGE
    parts = [
        beats_table(f, cfg, {UNPURGED: (MODELS_UN + ARMS, bases), PURGED: (MODELS_PG + ARMS, bases),
                             CONFIRM: (MODELS_CONF, PERSIST)}).assign(comparison="model vs baseline"),
        beats_table(f, cfg, {UNPURGED: (ARMS, ["E"]), PURGED: (ARMS, ["E"])}).assign(comparison="arm vs E"),
        beats_table(f, cfg, {UNPURGED: (["E"], ARMS), PURGED: (["E"], ARMS)}).assign(comparison="E vs arm"),
        beats_table(f, cfg, {UNPURGED: ([RES], [RL]), PURGED: ([RES], [RL])}).assign(comparison="arm vs arm"),
        beats_table(f, cfg, {UNPURGED: ([RL], [RES]), PURGED: ([RL], [RES])}).assign(comparison="arm vs arm"),
        beats_table(f, cfg, {PURGED: (["Persist-24h"], MODELS_PG + ARMS), UNPURGED: (["Persist-24h"], ARMS)}
                    ).assign(comparison="Persist-24h vs model"),
    ]
    return pd.concat(parts, ignore_index=True)


def beats_summary(be: pd.DataFrame) -> pd.DataFrame:
    return be.groupby(["comparison", "protocol", "model", "baseline"]).agg(
        sectors=("sector", "size"), beaten=("beats", "sum"),
        not_beaten=("sector", lambda s: ", ".join(str(x) for x in s[~be.loc[s.index, "beats"]]) or "—")).reset_index()


def water_table(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Water check of both arms (seed-42 refits on Kaggle; reports/tables/phase8_res_water_*.csv) next to E
    (step 7.2)."""
    td = cfg["paths"]["tables_dir"]
    ident = pd.read_csv(td / "phase8_res_water_identity.csv")
    w = pd.read_csv(td / "phase8_res_water_boxstats.csv")
    e = pd.read_csv(td / "phase7_water_boxstats.csv")
    e = e[e["config"] == "E"]
    cols = ["config", "sector", "minutes", "added_litres", "n", "mean", "median", "q1", "q3", "min", "max",
            "share_negative_pct", "share_zero_pct"]
    return pd.concat([w[cols], e[cols]], ignore_index=True), ident


def messages(cfg: dict, f: pd.DataFrame, be: pd.DataFrame) -> pd.DataFrame:
    """The numbers behind the six key messages (P8-D17), each with its source."""
    td = cfg["paths"]["tables_dir"]
    pg = cfg["phase8"]["pg_sectors"]
    u = f.groupby(["protocol", "config", "sector", "seed"])["MAE"].mean().groupby(["protocol", "config", "sector"]).mean()
    rows: list[dict] = []

    def add(msg: int, what: str, value: float | str, source: str) -> None:
        rows.append({"message": msg, "quantity": what, "value": value, "source": source})

    # 1: purge inflation (4-sector mean of the sector MAEs; per-sector range), and how many training rows remain
    for c in ["A", "B", "E", "ENS", *ARMS]:
        un = u.loc[UNPURGED, c].reindex(pg)
        pu = u.loc[PURGED, c].reindex(pg)
        add(1, f"{c}: MAE rise under the purge, mean of sectors 1, 2, 4, 5 (%)", 100 * (pu.mean() / un.mean() - 1),
            "phase8_81b_fold_metrics.csv")
        r = 100 * (pu / un - 1)
        add(1, f"{c}: MAE rise under the purge, per-sector range (%)", f"{r.min():.1f} to {r.max():.1f}",
            "phase8_81b_fold_metrics.csv")
    recs = [r for r in read_all(cfg, ["A-pg", "B-pg", "E-pg"]) if "train_rows_unpurged" in r]
    kept = np.array([r["train_rows"] / r["train_rows_unpurged"] for r in recs])
    add(1, "purged runs: share of the outer training rows kept after the purge (%), mean [min, max] over tasks",
        f"{100 * kept.mean():.1f} [{100 * kept.min():.1f}, {100 * kept.max():.1f}]", "Phase 7 purge records")
    # 2: E vs A, feature effect (B vs A), model effect within F1 (E vs B); purged and unpurged
    for proto in (PURGED, UNPURGED):
        m = {c: u.loc[proto, c].reindex(pg) for c in ["A", "B", "E"]}
        for lab, x, y in (("E vs A (total)", "E", "A"), ("B vs A (feature effect, XGB-M)", "B", "A"),
                          ("E vs B (algorithm effect on F1, both monotone)", "E", "B")):
            add(2, f"{proto}: {lab}, MAE reduction, mean of sectors 1, 2, 4, 5 (%)",
                100 * (1 - m[x].mean() / m[y].mean()), "phase8_81b_fold_metrics.csv")
            r = 100 * (1 - m[x] / m[y])
            add(2, f"{proto}: {lab}, MAE reduction, per-sector range (%)", f"{r.min():.1f} to {r.max():.1f}",
                "phase8_81b_fold_metrics.csv")
    # 3: Persist-24h vs the tree models under the purge (lower mean MAE; beats)
    b = be[(be["comparison"] == "model vs baseline") & (be["protocol"] == PURGED) & (be["baseline"] == "Persist-24h")]
    for s in pg:
        bs = b[b["sector"] == s]
        lower = [m for m in MODELS_PG + ARMS if not bs.loc[bs["model"] == m, "lower mean MAE"].iloc[0]]
        beat = [m for m in MODELS_PG + ARMS if bs.loc[bs["model"] == m, "beats"].iloc[0]]
        add(3, f"purged S{s}: models whose mean MAE is NOT below Persist-24h", ", ".join(lower) or "none",
            "phase8_81b_beats.csv")
        add(3, f"purged S{s}: models that beat Persist-24h (rule)", ", ".join(beat) or "none", "phase8_81b_beats.csv")
    # 4: constraint cost (grouped CV only; no unconstrained model was run with the purge) and water responses
    d = pd.read_csv(td / "phase7_ablation_decomposition.csv")
    for eff in ("constraint effect, ET (E − D)", "constraint effect, XGB (B − F)"):
        for met in ("MAE", "F1_macro"):
            x = d[(d["effect"] == eff) & (d["metric"] == met)]
            per = x[x["sector"] != "mean over sectors"]
            add(4, f"unpurged: {eff}, {met} difference, mean over sectors [per-sector range]",
                f"{float(x.loc[x['sector'] == 'mean over sectors', 'mean_diff'].iloc[0]):+.4f} "
                f"[{per['mean_diff'].min():+.4f}, {per['mean_diff'].max():+.4f}]", "phase7_ablation_decomposition.csv")
    w = pd.read_csv(td / "phase7_water_boxstats.csv")
    for c in ["A", "B", "C", "D", "E", "F"]:
        add(4, f"{c}: largest share of rows with a NEGATIVE predicted response to added water (%), step 7.2",
            float(w.loc[w["config"] == c, "share_negative_pct"].max()), "phase7_water_boxstats.csv")
    add(4, "purged runs of unconstrained models (D, F)", "none: the constraint cost under the purge is not measured",
        "PHASE7_PLAN §11-12")
    # 5: response of E to planned water (median Δ, % VWC) per added duration, mean over sectors
    e = w[w["config"] == "E"].groupby("minutes")["median"].mean()
    for mins, v in e.items():
        add(5, f"E (step 7.2): median predicted rise for +{mins} min of water, mean over sectors (% VWC)", float(v),
            "phase7_water_boxstats.csv")
    add(5, "Persist-24h response to planned water", "none by construction (no water input)", "P8-D03")
    # 6: rare classes
    pc = pd.read_csv(td / "phase7_3a_per_class.csv")
    rt = pd.read_csv(td / "phase7_3a_rare_class_training.csv")
    for (s, cl), g in rt[rt["config"] == "E"].groupby(["sector", "class"]):
        f1 = pc[(pc["config"] == "E") & (pc["sector"] == s) & (pc["class name"] == cl)]["f1"]
        add(6, f"E S{s} {cl}: F1 of the class; test rows in the affected folds; training rows of the class there",
            f"F1 {float(f1.iloc[0]):.3f}; test rows {int(g['class rows in test fold'].sum())} over {len(g)} "
            f"seed-folds; training rows {int(g['class rows in training folds'].max())}", "phase7_3a_*.csv")
    return pd.DataFrame(rows)


# ============================================================================================ main
def run(cfg: dict) -> None:
    td = cfg["paths"]["tables_dir"]
    f, fb = all_rows(cfg)
    f.to_csv(td / "phase8_81b_fold_metrics.csv", index=False)
    sm = sector_means(f)
    sm.to_csv(td / "phase8_81b_metrics.csv", index=False)
    rg = ridge_grids(fb)
    rg.to_csv(td / "phase8_81b_ridge_grids.csv", index=False)
    be = beats_all(f, cfg)
    be.to_csv(td / "phase8_81b_beats.csv", index=False)
    bs = beats_summary(be)
    bs.to_csv(td / "phase8_81b_beats_summary.csv", index=False)
    sk = skill_table(sm[~sm["config"].str.contains("13-value")])
    sk.to_csv(td / "phase8_81b_skill.csv", index=False)
    wt, ident = water_table(cfg)
    wt.to_csv(td / "phase8_81b_water.csv", index=False)
    wsum = wt.groupby("config").agg(max_share_negative_pct=("share_negative_pct", "max"),
                                    mean_share_zero_pct=("share_zero_pct", "mean"), cells=("n", "size"))
    wsum["passed (no negative response)"] = wsum["max_share_negative_pct"] == 0
    id_ok = bool(ident["reproduces"].all())
    ms = messages(cfg, f, be)
    ms.to_csv(td / "phase8_81b_messages.csv", index=False)

    keep = ["Persist-Last", "Persist-24h", "Ridge-Base", "Ridge-Eng", "E", "ENS", *ARMS]
    cell = sm[sm["config"].isin(keep) & sm["metric"].isin(["MAE", "RMSE", "R2", "F1_macro", "Accuracy"])]
    cell = cell.assign(v=cell.apply(lambda r: f"{r['mean']:.4g} ± {r['sd']:.2g}" if np.isfinite(r["sd"])
                                    else f"{r['mean']:.4g}", axis=1))
    wide = cell.pivot_table(index=["protocol", "metric", "config"], columns="sector", values="v", aggfunc="first")
    md = ["# Phase 8: extended Ridge grid (P8-D18) and step 8.1b arms R24 and RL (P8-D19, P8-D23)\n",
          f"**E-res (arm R24) and E-RL (arm RL) are {LABEL}.** Neither replaces E (ET-Eng-M) unless the member "
          "decides so.\n",
          "Recorded predictions only. \"Ridge-Base\" / \"Ridge-Eng\" = extended grid (1e-3 … 1e5), the reported "
          "baseline from P8-D18; the step 8.1 runs are labelled \"13-value grid\". Purged = 143-row purge, outer and "
          "inner, sectors 1, 2, 4, 5; persistence has no training, so its purged numbers are its seeds 42–46 numbers.\n",
          "## Amendment a: Ridge, 13-value vs extended grid\n", df_to_markdown(rg.round(4)),
          "\n## Metrics per sector (mean ± SD over seeds)\n", df_to_markdown(wide.reset_index()),
          "\n## Beats (lower mean MAE AND better in ≥ 20 of 25 seed–fold pairs): sectors beaten\n",
          df_to_markdown(bs),
          "\n## Beats, per sector\n",
          df_to_markdown(be.assign(**{"MAE model": be["MAE model"].round(4),
                                      "MAE baseline": be["MAE baseline"].round(4)})),
          "\n## MAE skill against Persist-Last\n",
          df_to_markdown(sk.pivot_table(index=["protocol", "config"], columns="sector", values="skill").round(3)
                         .reset_index()),
          f"\n## Water check of both arms (seed-42 refits on Kaggle) next to E (step 7.2)\n\n"
          f"Refits reproduce their records: **{'yes' if id_ok else 'NO'}** ({int(ident['reproduces'].sum())}/"
          f"{len(ident)}; max |Δ| = {ident['max_abs_diff_vs_recorded'].max():.2g}).\n\n",
          df_to_markdown(wsum.reset_index()), "\n\n",
          df_to_markdown(wt.groupby(["config", "minutes"])[["median", "share_negative_pct", "share_zero_pct"]]
                         .agg({"median": "mean", "share_negative_pct": "max", "share_zero_pct": "mean"}).round(4)
                         .reset_index()),
          "\n## Numbers behind the six key messages (P8-D17)\n",
          df_to_markdown(ms.assign(value=ms["value"].map(lambda v: f"{v:.4g}" if isinstance(v, float) else v)))]
    (td / "phase8_81b.md").write_text("\n".join(md), encoding="utf-8")
    print(df_to_markdown(rg.round(4)))
    print(df_to_markdown(bs))
    print(df_to_markdown(wsum.reset_index()), f"identity: {id_ok}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    a = ap.parse_args(argv)
    run(load_config(a.config))


if __name__ == "__main__":
    main()
