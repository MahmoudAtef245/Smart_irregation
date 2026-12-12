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
Later steps add the ablation, F1-definition and water-response tables to this module.
"""
from __future__ import annotations

import argparse

import pandas as pd

from src.data.audit import df_to_markdown
from src.evaluation.phase4_tables import load_level
from src.models.phase4 import REPRO
from src.utils import load_config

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


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase7.yaml")
    ap.add_argument("--stage", required=True, choices=["table3-existing"])
    ap.add_argument("--which", default="F")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    table3_existing(cfg, a.which)


if __name__ == "__main__":
    main()
