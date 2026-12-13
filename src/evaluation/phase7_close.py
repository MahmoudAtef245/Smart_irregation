"""Phase 7 closing table (step 8.0, no runs): E and ENS side by side under the three evaluations.

E (monotone Extra Trees, F1) and ENS = 0.5 B + 0.5 E, per sector and metric, mean ± SD over seeds of the
outer-fold means, from the recorded predictions only (every record file, ``phase7_store``), with the record
metric code (``phase7_confirm75.fold_rows``):
- seeds 42-46, unpurged (steps 7.2 / 7.4), all five sectors;
- seeds 47-51, unpurged (step 7.5), all five sectors;
- seeds 42-46, purged CV (E-pg; ENS-pg = 0.5 B-pg + 0.5 E-pg), sectors 1, 2, 4, 5 (sector 3 not estimable, P7-D26).

    python -m src.evaluation.phase7_close

Writes reports/tables/phase7_close_e_ens.csv and .md. Trains nothing and edits no record.
"""
from __future__ import annotations

import argparse

import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase7_analysis import ALL_METRICS
from src.evaluation.phase7_confirm75 import fold_rows, seed_units
from src.evaluation.phase7_store import read_all
from src.utils import load_config

SHOW = ["MAE", "RMSE", "R2", "F1_macro", "Accuracy"]


def summarise(u: pd.DataFrame, label: str) -> pd.DataFrame:
    """Mean and SD over seeds per (config, sector, metric) of the seed-level CV means."""
    g = u.groupby(["config", "sector"])[ALL_METRICS]
    m, s = g.mean().stack().rename("mean"), g.std(ddof=1).stack().rename("sd")
    out = pd.concat([m, s], axis=1).reset_index().rename(columns={"level_2": "metric"})
    out["evaluation"] = label
    out["n_seeds"] = int(u["seed"].nunique())
    return out


def build(cfg: dict) -> pd.DataFrame:
    P = cfg["phase7"]
    sectors = list(cfg["sectors"])
    pg_sectors = [s for s in sectors if s != 3]
    recs = read_all(cfg, ["B", "E", "B-pg", "E-pg"])
    old = fold_rows(cfg, [r for r in recs if r["seed"] in P["seeds"] and r["config"] in ("B", "E")],
                    ["E"], ("ENS", "B", "E"), P["seeds"], sectors)
    new = fold_rows(cfg, [r for r in recs if r["seed"] in P["confirm_seeds"] and r["config"] in ("B", "E")],
                    ["E"], ("ENS", "B", "E"), P["confirm_seeds"], sectors)
    pg = fold_rows(cfg, [r for r in recs if r["config"] in ("B-pg", "E-pg")],
                   ["E-pg"], ("ENS-pg", "B-pg", "E-pg"), P["seeds"], pg_sectors)
    pg["config"] = pg["config"].map({"E-pg": "E", "ENS-pg": "ENS"})
    t = pd.concat([summarise(seed_units(old), "seeds 42–46, unpurged"),
                   summarise(seed_units(new), "seeds 47–51, unpurged"),
                   summarise(seed_units(pg), "seeds 42–46, purged")], ignore_index=True)
    return t[["evaluation", "config", "sector", "metric", "mean", "sd", "n_seeds"]]


def to_markdown(t: pd.DataFrame) -> str:
    """One row per (evaluation, sector, metric) with E and ENS side by side, plus the mean MAE over sectors."""
    t = t[t["metric"].isin(SHOW)].copy()
    t["cell"] = t.apply(lambda r: f"{r['mean']:.4g} ± {r['sd']:.2g}", axis=1)
    w = t.pivot_table(index=["evaluation", "metric", "sector"], columns="config", values="cell", aggfunc="first")
    w = w.reset_index()
    order = {"seeds 42–46, unpurged": 0, "seeds 47–51, unpurged": 1, "seeds 42–46, purged": 2}
    w = w.sort_values(["evaluation", "metric", "sector"], key=lambda c: c.map(order) if c.name == "evaluation"
                      else c.map({m: i for i, m in enumerate(SHOW)}) if c.name == "metric" else c)
    mae = (t[t["metric"] == "MAE"].groupby(["evaluation", "config"])["mean"].mean().unstack()
           .reindex(order).reset_index())
    mae["sectors"] = ["1–5", "1–5", "1, 2, 4, 5"]
    head = ("# Phase 7 closing table: E and ENS side by side (mean ± SD over seeds)\n\n"
            "E = monotone Extra Trees on F1; ENS = 0.5 B + 0.5 E (fixed weights). Recorded predictions only. "
            "The purged CV has no sector 3 (not estimable, P7-D26) and is never compared with the paper.\n\n"
            "## Mean MAE over sectors (% VWC)\n\n" + df_to_markdown(mae.round(4)) +
            "\n\n## Per sector and metric\n\n")
    return head + df_to_markdown(w[["evaluation", "metric", "sector", "E", "ENS"]]) + "\n"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    td = cfg["paths"]["tables_dir"]
    t = build(cfg)
    t.to_csv(td / "phase7_close_e_ens.csv", index=False)
    (td / "phase7_close_e_ens.md").write_text(to_markdown(t), encoding="utf-8")
    print(to_markdown(t)[:1500])


if __name__ == "__main__":
    main()
