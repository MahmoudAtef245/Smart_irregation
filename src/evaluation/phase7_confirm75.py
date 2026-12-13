"""Phase 7 step 7.5 (fresh seeds 47-51) and the purged CV: tables from recorded predictions only.

Written and committed before any step 7.5 or purged-CV result was read (P7-D25 to P7-D27, PHASE7_PLAN §11-12).
Reads every record file through ``phase7_store`` and the record metric code; edits nothing.

    python -m src.evaluation.phase7_confirm75 --stage s75
    python -m src.evaluation.phase7_confirm75 --stage purge

--stage s75 (A, B, E on seeds 47-51; ENS = 0.5 B + 0.5 E with the fixed weights):
- win / tie / loss at 2 d.p. against Table 3 with the unrounded "better" count, for A, B, E, ENS (seeds 47-51);
- head-to-head against A per cell, for ENS and E: mean of the 25 seed-fold differences and better in k of 25;
- water check: the seed-47 refits of B and E (Kaggle water stage, ``phase7_75_water_*``); delta_ENS =
  0.5 delta_B + 0.5 delta_E row by row; E alone from its own deltas;
- seeds 47-51 next to seeds 42-46 for A, B, E, ENS per sector and metric, with the outcome against the paper at
  2 d.p. under each seed set and whether it stays the same.
--stage purge (A-pg, B-pg, E-pg on seeds 42-46, sectors 1, 2, 4, 5; ENS-pg = 0.5 B-pg + 0.5 E-pg):
- rows removed by the purge per (sector, seed, fold), and sector 3's counts (not estimable, P7-D26);
- head-to-head ENS-pg vs A-pg and E-pg vs A-pg per cell (k of 25), with the L0 head-to-head beside it;
- the pre-registered reading (plan §12 item 4) under purge and under L0 for the same four sectors;
- change from L0 to purged per configuration, sector and metric (seed-paired, k/5).
Never compared with the paper's Table 3 (purge).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.metrics import regression_and_class_metrics
from src.evaluation.phase7_analysis import ALL_METRICS, HIGHER, TABLE3
from src.evaluation.phase7_ensemble74 import ensemble_water, wtl_cells
from src.evaluation.phase7_store import read_all
from src.models import phase4
from src.models.phase7 import get_data, spec_of, strict_purge
from src.utils import PROJECT_ROOT, load_config

H2H_METRICS = TABLE3 + ["RMSE"]
CMP_METRICS = TABLE3 + ["RMSE"]


# ------------------------------------------------------------------------------------------- fold-level metrics
def fold_rows(cfg: dict, recs: list[dict], configs: list[str], ens: tuple[str, str, str] | None,
              seeds: list[int], sectors: list[int]) -> pd.DataFrame:
    """Per-fold metrics of ``configs`` (from their records) and of the equal-weight ensemble ``ens`` =
    (name, member1, member2), recomputed with the record metric code. Refuses a missing task."""
    by = {(r["config"], r["sector"], r["seed"], r["fold"]): r for r in recs}
    rows = []
    for s in sectors:
        th = cfg["thresholds"][s]
        for seed in seeds:
            for k in cfg["phase7"]["folds"]:
                for c in configs:
                    r = by.get((c, s, seed, k))
                    if r is None:
                        raise SystemExit(f"missing record {c} S{s} seed {seed} fold {k}")
                    rows.append({"config": c, "sector": s, "seed": seed, "fold": k} | {m: r[m] for m in ALL_METRICS})
                if ens:
                    name, m1, m2 = ens
                    r1, r2 = by.get((m1, s, seed, k)), by.get((m2, s, seed, k))
                    if r1 is None or r2 is None:
                        raise SystemExit(f"{name}: member record missing S{s} seed {seed} fold {k}")
                    te = np.asarray(r1["te"], dtype=int)
                    if not np.array_equal(te, np.asarray(r2["te"], dtype=int)):
                        raise SystemExit(f"{name}: members have different test rows S{s} seed {seed} fold {k}")
                    y = get_data(cfg, s, spec_of(cfg, m1)["fs"])["y"]
                    p = 0.5 * np.asarray(r1["p"], float) + 0.5 * np.asarray(r2["p"], float)
                    met = regression_and_class_metrics(y[te], p, th)
                    rows.append({"config": name, "sector": s, "seed": seed, "fold": k} | {m: met[m] for m in ALL_METRICS})
    return pd.DataFrame(rows)


def seed_units(f: pd.DataFrame) -> pd.DataFrame:
    """Seed-level CV means (mean of the outer folds), the per-fold -> per-seed aggregation of every table."""
    return f.groupby(["config", "sector", "seed"])[ALL_METRICS].mean().reset_index()


def head_to_head(f: pd.DataFrame, x: str, y: str, sectors: list[int], label: str) -> pd.DataFrame:
    """x vs y per sector and metric over the paired (seed, fold) units: mean difference and x better in k of n."""
    a = f[f["config"] == x].set_index(["sector", "seed", "fold"])
    b = f[f["config"] == y].set_index(["sector", "seed", "fold"])
    rows = []
    for s in sectors:
        for m in H2H_METRICS:
            d = (a.loc[s][m] - b.loc[s][m]).dropna()
            k = int(((d > 0) if HIGHER[m] else (d < 0)).sum())
            rows.append({"comparison": label, "sector": s, "metric": m, f"{x} mean": a.loc[s][m].mean(),
                         f"{y} mean": b.loc[s][m].mean(), "mean difference": d.mean(),
                         "better in (seed-fold pairs)": f"{k}/{len(d)}"})
    return pd.DataFrame(rows).rename(columns={f"{x} mean": "x mean", f"{y} mean": "y mean"})


def reading(u: pd.DataFrame, x: str, y: str, sectors: list[int], cells_needed: int) -> dict:
    """Plan §12 item 4: x beats y if its mean MAE over ``sectors`` is lower and it is better on the mean in more
    than ``cells_needed`` of the Table 3 cells of those sectors."""
    ux = u[u["config"] == x].groupby("sector")[TABLE3].mean()
    uy = u[u["config"] == y].groupby("sector")[TABLE3].mean()
    better = sum(int((ux.loc[s, m] > uy.loc[s, m]) if HIGHER[m] else (ux.loc[s, m] < uy.loc[s, m]))
                 for s in sectors for m in TABLE3)
    mx, my = float(ux.loc[sectors, "MAE"].mean()), float(uy.loc[sectors, "MAE"].mean())
    return {"x": x, "y": y, "sectors": ",".join(map(str, sectors)), f"mean MAE x": mx, "mean MAE y": my,
            "cells x better": f"{better}/{len(sectors) * len(TABLE3)}",
            "x beats y (pre-registered reading)": bool(mx < my and better > cells_needed)}


def outcome2(mean: float, pub: float, m: str) -> str:
    rd = round(mean, 2)
    return "tie" if rd == round(pub, 2) else ("win" if (rd > pub if HIGHER[m] else rd < pub) else "loss")


# ------------------------------------------------------------------------------------------------- step 7.5
def stage_s75(cfg: dict) -> None:
    td = cfg["paths"]["tables_dir"]
    P = cfg["phase7"]
    sectors = list(cfg["sectors"])
    recs = read_all(cfg, ["A", "B", "E"])
    ens = ("ENS", "B", "E")
    f_new = fold_rows(cfg, [r for r in recs if r["seed"] in P["confirm_seeds"]], ["A", "B", "E"], ens,
                      P["confirm_seeds"], sectors)
    f_old = fold_rows(cfg, [r for r in recs if r["seed"] in P["seeds"]], ["A", "B", "E"], ens, P["seeds"], sectors)
    f_new.to_csv(td / "phase7_75_fold_metrics.csv", index=False)
    u_new, u_old = seed_units(f_new), seed_units(f_old)
    # (1) win / tie / loss on seeds 47-51
    rows, cells = zip(*(wtl_cells(cfg, u_new, c) for c in ("A", "B", "E", "ENS")))
    wtl = pd.DataFrame(list(rows))
    rows_o, _ = zip(*(wtl_cells(cfg, u_old, c) for c in ("A", "B", "E", "ENS")))
    wtl_o = pd.DataFrame(list(rows_o))
    wtl.to_csv(td / "phase7_75_win_tie_loss.csv", index=False)
    pd.concat(cells).to_csv(td / "phase7_75_win_tie_loss_cells.csv", index=False)
    # (2) head-to-head against A (seeds 47-51; seeds 42-46 beside)
    h2h = pd.concat([head_to_head(f_new, x, "A", sectors, f"{x} − A, seeds 47–51") for x in ("ENS", "E")] +
                    [head_to_head(f_old, x, "A", sectors, f"{x} − A, seeds 42–46") for x in ("ENS", "E")])
    h2h.to_csv(td / "phase7_75_vs_A.csv", index=False)
    # (3) seeds 47-51 next to 42-46, with the outcome against the paper
    cmp_rows = []
    for c in ("A", "B", "E", "ENS"):
        for s in sectors:
            for m in CMP_METRICS:
                vo = u_old[(u_old["config"] == c) & (u_old["sector"] == s)][m]
                vn = u_new[(u_new["config"] == c) & (u_new["sector"] == s)][m]
                pub = cfg["paper_table3"][s].get(m)
                row = {"config": c, "sector": s, "metric": m, "seeds 42–46 (mean ± SD)": f"{vo.mean():.3f} ± {vo.std(ddof=1):.3f}",
                       "seeds 47–51 (mean ± SD)": f"{vn.mean():.3f} ± {vn.std(ddof=1):.3f}",
                       "47–51 − 42–46": vn.mean() - vo.mean(), "published": "not stated in the paper" if pub is None else pub}
                if pub is None:
                    row |= {"outcome 42–46": "n/a", "outcome 47–51": "n/a", "same outcome": "n/a"}
                else:
                    o1, o2 = outcome2(vo.mean(), pub, m), outcome2(vn.mean(), pub, m)
                    row |= {"outcome 42–46": o1, "outcome 47–51": o2, "same outcome": "yes" if o1 == o2 else "NO"}
                cmp_rows.append(row)
    cmp = pd.DataFrame(cmp_rows)
    cmp.to_csv(td / "phase7_75_seed_sets.csv", index=False)
    same = cmp[cmp["same outcome"] != "n/a"].groupby("config")["same outcome"].apply(lambda v: f"{(v == 'yes').sum()}/{len(v)}")
    # (4) water check, seed 47 (B, E refits on Kaggle)
    ident = pd.read_csv(td / "phase7_75_water_identity.csv")
    deltas = pd.read_csv(td / "phase7_75_water_deltas.csv.gz")
    w_ens = ensemble_water(deltas, P["water"]["flow_rate"])
    w_e = pd.read_csv(td / "phase7_75_water_boxstats.csv")
    w_e = w_e[w_e["config"] == "E"]
    wst = pd.concat([w_ens, w_e[w_ens.columns.intersection(w_e.columns)]], ignore_index=True)
    wst.to_csv(td / "phase7_75_water_ens_e.csv", index=False)
    wsum = wst.groupby("config").agg(max_share_negative_pct=("share_negative_pct", "max"), cells=("n", "size"))
    wsum["passed"] = wsum["max_share_negative_pct"] == 0
    id_ok = bool(ident["reproduces"].all())
    # summary markdown
    h2h_c = h2h[h2h["metric"].isin(TABLE3)].copy()
    h2h_c["x better on the mean"] = [(r["x mean"] > r["y mean"]) if HIGHER[r["metric"]] else (r["x mean"] < r["y mean"])
                                     for _, r in h2h_c.iterrows()]
    h2h_sum = h2h_c.groupby("comparison")["x better on the mean"].agg(lambda v: f"{int(v.sum())}/{len(v)}").reset_index()
    md = ("# Step 7.5: confirmation on fresh seeds 47–51 (A, B, E; ENS = 0.5 B + 0.5 E)\n\n"
          "Records: every record file (`phase7_store`, P7-D25). Seeds 47–51 were never used for any choice. R is not "
          "run on these seeds (P7-D24), so there is no reproduction column.\n\n"
          "## Win / tie / loss against Table 3 at 2 d.p. (20 cells; unrounded better beside)\n\n### Seeds 47–51\n\n" +
          df_to_markdown(wtl) + "\n\n### Seeds 42–46 (for comparison; same code path)\n\n" + df_to_markdown(wtl_o) +
          "\n\n## Head-to-head against A (cells where x is better on the mean, of 20)\n\n" + df_to_markdown(h2h_sum) +
          "\n\n## Head-to-head against A per cell (mean difference x − A; better in k of 25 seed–fold pairs)\n\n" +
          df_to_markdown(h2h.round(4)) +
          "\n\n## Outcome against the paper: same under both seed sets (Table 3 cells)\n\n" +
          df_to_markdown(same.reset_index().rename(columns={"same outcome": "cells with the same outcome"})) +
          "\n\n## Water check (seed 47; refits on Kaggle)\n\n"
          f"Refits reproduce their records: **{'yes' if id_ok else 'NO'}** ({int(ident['reproduces'].sum())}/{len(ident)}; "
          f"max |Δ| = {ident['max_abs_diff_vs_recorded'].max():.2g}). Δ_ENS = 0.5 Δ_B + 0.5 Δ_E row by row.\n\n" +
          df_to_markdown(wsum.reset_index()) + "\n\n" +
          df_to_markdown(wst.groupby(["config", "minutes"])[["median", "share_negative_pct"]]
                         .agg({"median": "mean", "share_negative_pct": "max"}).round(4).reset_index()) +
          "\n\n## Seeds 47–51 next to seeds 42–46, per configuration, sector and metric\n\n" + df_to_markdown(cmp.round(4)) + "\n")
    (td / "phase7_75.md").write_text(md, encoding="utf-8")
    print(wtl.to_string())
    print(h2h_sum.to_string())
    print(same.to_string())
    print(wsum.to_string(), f"identity: {id_ok}")


# ---------------------------------------------------------------------------------------------- purged CV
def s3_counts(cfg: dict) -> pd.DataFrame:
    """Training rows left by the purge in sector 3 (not estimable, P7-D26); fold structure only, no model."""
    H = cfg["phase7"]["purge_rows"]
    d = get_data(cfg, 3, "F0")
    n = len(d["y"])
    rows = []
    for seed in cfg["phase7"]["seeds"]:
        for k, (tr, te) in enumerate(phase4.outer_folds(cfg, d, seed, False)):
            tp = strict_purge(tr, te, n, H)
            rows.append({"sector": 3, "seed": seed, "fold": k, "train_rows_unpurged": len(tr), "train_rows": len(tp),
                         "removed": len(tr) - len(tp), "kept_pct": 100 * len(tp) / len(tr), "status": "not estimable"})
    return pd.DataFrame(rows)


def stage_purge(cfg: dict) -> None:
    td = cfg["paths"]["tables_dir"]
    P = cfg["phase7"]
    sectors = [s for s in cfg["sectors"] if s != 3]          # P7-D26: S3 not estimable
    recs = read_all(cfg, ["A", "B", "E", "A-pg", "B-pg", "E-pg"])
    pg = [r for r in recs if r["config"].endswith("-pg")]
    l0 = [r for r in recs if r["config"] in ("A", "B", "E") and r["seed"] in P["seeds"]]
    f_pg = fold_rows(cfg, pg, ["A-pg", "B-pg", "E-pg"], ("ENS-pg", "B-pg", "E-pg"), P["seeds"], sectors)
    f_l0 = fold_rows(cfg, l0, ["A", "B", "E"], ("ENS", "B", "E"), P["seeds"], sectors)
    f_pg.to_csv(td / "phase7_purge_fold_metrics.csv", index=False)
    u_pg, u_l0 = seed_units(f_pg), seed_units(f_l0)
    # rows removed
    rem = pd.DataFrame([{"config": r["config"], "sector": r["sector"], "seed": r["seed"], "fold": r["fold"],
                         "train_rows_unpurged": r["train_rows_unpurged"], "train_rows": r["train_rows"],
                         "removed": r["train_rows_unpurged"] - r["train_rows"],
                         "kept_pct": 100 * r["train_rows"] / r["train_rows_unpurged"], "status": "run"} for r in pg])
    rem = pd.concat([rem, s3_counts(cfg).assign(config="all")], ignore_index=True)
    rem.to_csv(td / "phase7_purge_rows.csv", index=False)
    rem_s = rem.groupby(["sector", "status"]).agg(kept_pct_min=("kept_pct", "min"), kept_pct_max=("kept_pct", "max"),
                                                  train_rows_min=("train_rows", "min")).round(1).reset_index()
    # head-to-head under purge and under L0
    h2h = pd.concat([head_to_head(f_pg, "ENS-pg", "A-pg", sectors, "ENS − A, purged"),
                     head_to_head(f_l0, "ENS", "A", sectors, "ENS − A, L0"),
                     head_to_head(f_pg, "E-pg", "A-pg", sectors, "E − A, purged"),
                     head_to_head(f_l0, "E", "A", sectors, "E − A, L0")])
    h2h.to_csv(td / "phase7_purge_vs_A.csv", index=False)
    need = len(sectors) * len(TABLE3) // 2
    rd = pd.DataFrame([reading(u_pg, "ENS-pg", "A-pg", sectors, need) | {"protocol": "purged"},
                       reading(u_l0, "ENS", "A", sectors, need) | {"protocol": "L0"},
                       reading(u_pg, "E-pg", "A-pg", sectors, need) | {"protocol": "purged"},
                       reading(u_l0, "E", "A", sectors, need) | {"protocol": "L0"}])
    rd.to_csv(td / "phase7_purge_reading.csv", index=False)
    # change from L0 to purged
    ch = []
    for c in ("A", "B", "E", "ENS"):
        a = u_pg[u_pg["config"] == f"{c}-pg"].set_index(["sector", "seed"])
        b = u_l0[u_l0["config"] == c].set_index(["sector", "seed"])
        for s in sectors:
            for m in CMP_METRICS:
                d = (a.loc[s][m] - b.loc[s][m]).dropna()
                worse = int(((d < 0) if HIGHER[m] else (d > 0)).sum())
                ch.append({"config": c, "sector": s, "metric": m, "L0 mean": b.loc[s][m].mean(),
                           "purged mean": a.loc[s][m].mean(), "purged − L0": d.mean(),
                           "change (%)": 100 * d.mean() / b.loc[s][m].mean(), "purged worse (seeds)": f"{worse}/{len(d)}"})
    chd = pd.DataFrame(ch)
    chd.to_csv(td / "phase7_purge_change.csv", index=False)
    md = ("# Purged CV (PHASE7_PLAN §11–12): A, B, E and ENS with 143 rows purged on both sides of every test block, "
          "outer and inner folds; seeds 42–46\n\n**Robustness table only: never compared with the paper's Table 3.** "
          "Sector 3 is not estimable under the purge (P7-D26); the L0 columns use the same four sectors.\n\n"
          "## Pre-registered reading (plan §12 item 4)\n\n" + df_to_markdown(rd.round(4)) +
          "\n\n## Training rows kept by the purge (outer fold; per sector)\n\n" + df_to_markdown(rem_s) +
          "\n\n## Head-to-head against A per cell (mean difference x − A; better in k of 25 seed–fold pairs)\n\n" +
          df_to_markdown(h2h.round(4)) + "\n\n## Change from L0 to purged (seed-paired)\n\n" + df_to_markdown(chd.round(4)) + "\n")
    (td / "phase7_purge.md").write_text(md, encoding="utf-8")
    print(rd.to_string())
    print(chd.groupby(["config", "metric"])["purged − L0"].mean().unstack().round(4).to_string())


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    ap.add_argument("--stage", choices=["s75", "purge"], required=True)
    a = ap.parse_args(argv)
    cfg = load_config(PROJECT_ROOT / a.config)
    stage_s75(cfg) if a.stage == "s75" else stage_purge(cfg)


if __name__ == "__main__":
    main()
