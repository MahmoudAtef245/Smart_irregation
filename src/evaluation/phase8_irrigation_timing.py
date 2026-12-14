"""Phase 8, P8-D31: do irrigation events start at lower soil moisture than the rest of the rows? (descriptive)

    python -m src.evaluation.phase8_irrigation_timing

Per sector, from the Track R file (all rows) and the events of P8-D25:
- primary: ``soil_moisture`` at t0 - 1 (last reading before the event) vs ``soil_moisture`` of every row without
  irrigation that is not the row before an event; secondary: the same with ``sm_mean_24h``;
- also: ``soil_moisture`` of rows with planned water (``water_vol_to_24h`` > 0) vs rows without.
A sector supports the pattern if the median before events is lower than the comparison median and more than half
of the events start below the comparison median; the data support it if this holds in at least 3 of 5 sectors.
No test statistics (rows are autocorrelated). Output: reports/tables/phase8_82_irrigation_timing.csv.
Post hoc, labelled and not used by the rule: the same comparison within the irrigation season
(reports/tables/phase8_82_irrigation_timing_in_season_posthoc.csv).
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.evaluation.phase8_irrigation import events
from src.utils import load_config

MIN_SECTORS = 3          # P8-D31: sectors needed for "the data support it"


def timing(df: pd.DataFrame, sector: int) -> list[dict]:
    """Rows of the timing table for one sector file (primary and secondary measure, and the water-input contrast)."""
    d = df.reset_index(drop=True)
    ev = events(d)
    t0 = ev["t0"].to_numpy(int)
    t0 = t0[t0 > 0]
    before = t0 - 1
    mins = d["irrigation_duration_minutes"].fillna(0).to_numpy(float)
    comp = np.ones(len(d), bool)
    comp[mins > 0] = False
    comp[before] = False
    out = []
    for col, role in [("soil_moisture", "primary"), ("sm_mean_24h", "secondary")]:
        x = d[col].to_numpy(float)
        xb = x[before][np.isfinite(x[before])]
        xc = x[comp & np.isfinite(x)]
        mc = float(np.median(xc))
        out.append({"sector": sector, "measure": role, "variable": col, "group A": "before irrigation events (t0 - 1)",
                    "n A": len(xb), "median A": float(np.median(xb)), "group B": "rows without irrigation",
                    "n B": len(xc), "median B": mc, "median A - median B": float(np.median(xb)) - mc,
                    "share of A below median B (%)": 100 * float(np.mean(xb < mc))})
    x = d["soil_moisture"].to_numpy(float)
    w = d["water_vol_to_24h"].to_numpy(float)
    a, b = x[(w > 0) & np.isfinite(x)], x[(w == 0) & np.isfinite(x)]
    out.append({"sector": sector, "measure": "water input", "variable": "soil_moisture",
                "group A": "rows with planned water (water_vol_to_24h > 0)", "n A": len(a), "median A": float(np.median(a)),
                "group B": "rows without planned water", "n B": len(b), "median B": float(np.median(b)),
                "median A - median B": float(np.median(a) - np.median(b)),
                "share of A below median B (%)": 100 * float(np.mean(a < np.median(b)))})
    return out


def support(tab: pd.DataFrame) -> pd.DataFrame:
    """Per sector: does the primary measure support the pattern (P8-D31 rule)?"""
    p = tab[tab["measure"] == "primary"].copy()
    p["supports"] = (p["median A - median B"] < 0) & (p["share of A below median B (%)"] > 50)
    return p[["sector", "median A - median B", "share of A below median B (%)", "supports"]]


def in_season_posthoc(df: pd.DataFrame, sector: int) -> dict:
    """POST HOC (not part of the P8-D31 rule): the primary measure with the comparison rows restricted to the
    irrigation season of the sector (from the first to the last event start), i.e. without the dry-down tail."""
    d = df.reset_index(drop=True)
    t0 = events(d)["t0"].to_numpy(int)
    t0 = t0[t0 > 0]
    lo, hi = int(t0.min()), int(t0.max())
    mins = d["irrigation_duration_minutes"].fillna(0).to_numpy(float)
    comp = np.zeros(len(d), bool)
    comp[lo:hi + 1] = True
    comp[mins > 0] = False
    comp[t0 - 1] = False
    x = d["soil_moisture"].to_numpy(float)
    xb = x[t0 - 1][np.isfinite(x[t0 - 1])]
    xc = x[comp & np.isfinite(x)]
    mc = float(np.median(xc))
    share = 100 * float(np.mean(xb < mc))
    return {"sector": sector, "season start": d["ts"].iat[lo], "season end": d["ts"].iat[hi], "n A": len(xb),
            "median A (before events)": float(np.median(xb)), "n B": len(xc),
            "median B (in-season rows without irrigation)": mc, "median A - median B": float(np.median(xb)) - mc,
            "share of A below median B (%)": share, "rows after the last event": len(d) - hi - 1,
            "pattern (post hoc)": bool(float(np.median(xb)) < mc and share > 50)}


def run(cfg: dict) -> pd.DataFrame:
    from src.models import phase7 as p7
    rows, post = [], []
    for s in cfg["sectors"]:
        df = p7.get_data(cfg, s, "F1")["df"]
        rows += timing(df, s)
        post.append(in_season_posthoc(df, s))
    tab = pd.DataFrame(rows)
    sup = support(tab)
    tab = tab.merge(sup[["sector", "supports"]].rename(columns={"supports": "sector supports (primary)"}),
                    on="sector", how="left")
    n = int(sup["supports"].sum())
    tab["data support (>= 3 of 5 sectors)"] = n >= MIN_SECTORS
    tab.to_csv(cfg["paths"]["tables_dir"] / "phase8_82_irrigation_timing.csv", index=False)
    print(tab.round(3).to_string(index=False))
    print(f"sectors supporting (primary): {n} of {len(sup)} -> data support: {n >= MIN_SECTORS}")
    ph = pd.DataFrame(post)
    ph.to_csv(cfg["paths"]["tables_dir"] / "phase8_82_irrigation_timing_in_season_posthoc.csv", index=False)
    print("POST HOC, in season only (not used by the rule):")
    print(ph.round(3).to_string(index=False))
    return tab


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    a = ap.parse_args(argv)
    run(load_config(a.config))


if __name__ == "__main__":
    main()
