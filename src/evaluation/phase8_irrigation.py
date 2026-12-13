"""Phase 8 (P8-D25): observed irrigation response, a PLAUSIBILITY CHECK of the models' predicted water response.

Descriptive only; trains nothing; not a validation of a causal effect. Written and committed before the observed
response was computed.

    python -m src.evaluation.phase8_irrigation

Definitions (P8-D25):
- Event: a maximal group of irrigation rows (``irrigation_duration_minutes`` > 0) in which consecutive irrigation rows
  are at most 60 min apart; event start t0 = its first row.
- Size V = ``water_vol_to_24h``(t0): the litres in rows t0 ... t0+143 (the model's water input at t0).
- Observed change dobs = ``target_mean_24h``(t0) - ``sm_mean_24h``(t0 - 1). Events with a missing value or t0 = 0
  are dropped and counted.
- Reference: median of ``target_mean_24h``(t) - ``sm_mean_24h``(t) over rows with ``water_vol_to_24h``(t) = 0, used if
  at least 30 such rows have both values. Observed effect = median dobs of a bin - reference (raw median if no
  usable reference; marked).
- Bins of V (L): (0, 22], (22, 49.5], (49.5, 99], (99, 165], (165, 231] compared with +10, +30, +60, +120, +180 min
  (x 1.1 L/min); > 231 L reported, not compared. A bin is compared only with >= 5 events.
- Predicted rise: median over all test rows of the seed-42 unpurged refits (E: phase7_water_deltas.csv.gz;
  E-res, E-RL: phase8_res_water_deltas.csv.gz), and over the rows with water_vol_to_24h = 0; plus the seed-47
  purged refits of E-res-pg and E-pg (phase8_conf_water_deltas.csv.gz) if present.
- Flag: predicted > 2 x observed effect when the effect is > 0; "observed effect not positive" when the effect is
  <= 0 and the predicted rise > 0.

Outputs (reports/tables/): phase8_irrigation_events.csv, phase8_irrigation_bins.csv, phase8_irrigation_compare.csv,
phase8_irrigation.md.
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.data.audit import df_to_markdown
from src.utils import load_config

GAP_MIN = 60                                   # max minutes between irrigation rows of one event
EDGES = [0.0, 22.0, 49.5, 99.0, 165.0, 231.0]  # bin edges (L); > 231 L not compared
BIN_MINUTES = [10, 30, 60, 120, 180]           # added minutes each compared bin is matched with
MIN_EVENTS = 5
MIN_REF_ROWS = 30
FACTOR = 2.0
H = 143                                        # window rows after t0 (the target and the water input use t ... t+143)


def bin_label(v: float) -> str:
    if not v > 0:
        return "0 L"
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        if lo < v <= hi:
            return f"({lo:g}, {hi:g}]"
    return f"> {EDGES[-1]:g}"


def bin_minutes(label: str) -> int | None:
    labels = [f"({lo:g}, {hi:g}]" for lo, hi in zip(EDGES[:-1], EDGES[1:])]
    return BIN_MINUTES[labels.index(label)] if label in labels else None


def events(df: pd.DataFrame) -> pd.DataFrame:
    """Irrigation events of one sector file (rows in file order) with V and the observed change."""
    d = df.reset_index(drop=True)
    mins = d["irrigation_duration_minutes"].fillna(0).to_numpy(float)
    ts = pd.to_datetime(d["ts"]).to_numpy()
    idx = np.flatnonzero(mins > 0)
    groups: list[list[int]] = []
    for i in idx:
        if groups and (ts[i] - ts[groups[-1][-1]]) <= np.timedelta64(GAP_MIN, "m"):
            groups[-1].append(int(i))
        else:
            groups.append([int(i)])
    rows = []
    for g in groups:
        t0 = g[0]
        after = d["target_mean_24h"].iat[t0]
        before = d["sm_mean_24h"].iat[t0 - 1] if t0 > 0 else np.nan
        v = d["water_vol_to_24h"].iat[t0]
        ok = t0 > 0 and np.isfinite(after) and np.isfinite(before) and np.isfinite(v)
        rows.append({"t0": t0, "ts": pd.Timestamp(ts[t0]), "irrigation_rows": len(g),
                     "event_minutes": float(mins[g].sum()), "V_litres": v, "mean_after": after,
                     "mean_before": before, "dobs": after - before if ok else np.nan, "used": bool(ok),
                     "bin": bin_label(v) if ok else None})
    return pd.DataFrame(rows)


def reference(df: pd.DataFrame) -> tuple[float, int]:
    """(median of target_mean_24h - sm_mean_24h over rows without planned water, number of such rows)."""
    d = df.reset_index(drop=True)
    m = (d["water_vol_to_24h"] == 0) & d["target_mean_24h"].notna() & d["sm_mean_24h"].notna()
    x = (d.loc[m, "target_mean_24h"] - d.loc[m, "sm_mean_24h"]).to_numpy(float)
    return (float(np.median(x)) if len(x) else np.nan), int(len(x))


def bins_table(ev: pd.DataFrame, ref: float, n_ref: int, sector: int) -> pd.DataFrame:
    """Per bin: events, median and IQR of dobs, reference, observed effect, whether it is compared."""
    use_ref = n_ref >= MIN_REF_ROWS and np.isfinite(ref)
    rows = []
    labels = [f"({lo:g}, {hi:g}]" for lo, hi in zip(EDGES[:-1], EDGES[1:])] + [f"> {EDGES[-1]:g}"]
    u = ev[ev["used"]]
    for lab in labels:
        x = u.loc[u["bin"] == lab, "dobs"].to_numpy(float)
        med = float(np.median(x)) if len(x) else np.nan
        q1, q3 = (np.percentile(x, [25, 75]) if len(x) else (np.nan, np.nan))
        mins = bin_minutes(lab)
        notes = []
        if mins is None:
            notes.append(f"not compared (> {EDGES[-1]:g} L)")
        elif len(x) < MIN_EVENTS:
            notes.append("too few events")
        if not use_ref:
            notes.append("no usable reference: raw median")
        rows.append({"sector": sector, "bin (L)": lab, "compared with (min)": mins, "events": len(x),
                     "median dobs": med, "q1 dobs": q1, "q3 dobs": q3,
                     "reference": ref if use_ref else np.nan, "reference rows": n_ref,
                     "reference used": use_ref, "observed effect": med - ref if use_ref else med,
                     "compared": bool(mins is not None and len(x) >= MIN_EVENTS), "note": "; ".join(notes)})
    return pd.DataFrame(rows)


def flag(pred: float, eff: float) -> str:
    """P8-D25 flag for one predicted median rise vs one observed effect."""
    if not (np.isfinite(pred) and np.isfinite(eff)):
        return ""
    if eff > 0:
        return f"predicted > {FACTOR:g} × observed" if pred > FACTOR * eff else ""
    return "observed effect not positive" if pred > 0 else ""


def predicted(deltas: pd.DataFrame, w_by_sector: dict[int, np.ndarray]) -> pd.DataFrame:
    """Median predicted rise per (config, sector, minutes) over all rows and over rows without planned water."""
    rows = []
    for (c, s, mins), g in deltas.groupby(["config", "sector", "minutes"]):
        w = w_by_sector[int(s)][g["row"].to_numpy(int)]
        z = g.loc[w == 0, "delta_vwc"].to_numpy(float)
        rows.append({"config": c, "sector": int(s), "minutes": int(mins), "predicted median (all rows)":
                     float(g["delta_vwc"].median()), "rows": len(g),
                     "predicted median (no planned water)": float(np.median(z)) if len(z) else np.nan,
                     "rows without planned water": len(z)})
    return pd.DataFrame(rows)


def compare(bins: pd.DataFrame, pred: pd.DataFrame) -> pd.DataFrame:
    """Every compared bin next to every model's predicted rise for the matched added volume, with flags."""
    b = bins[bins["compared"]]
    j = b.merge(pred, left_on=["sector", "compared with (min)"], right_on=["sector", "minutes"], how="inner")
    j["ratio (all rows)"] = np.where(j["observed effect"] > 0, j["predicted median (all rows)"] / j["observed effect"], np.nan)
    j["flag (all rows)"] = [flag(p, e) for p, e in zip(j["predicted median (all rows)"], j["observed effect"])]
    j["flag (no planned water)"] = [flag(p, e) for p, e in zip(j["predicted median (no planned water)"], j["observed effect"])]
    cols = ["config", "sector", "bin (L)", "minutes", "events", "observed effect", "reference used",
            "predicted median (all rows)", "ratio (all rows)", "flag (all rows)",
            "predicted median (no planned water)", "flag (no planned water)"]
    return j[cols].sort_values(["config", "sector", "minutes"]).reset_index(drop=True)


def load_deltas(cfg: dict) -> pd.DataFrame:
    td = cfg["paths"]["tables_dir"]
    seed = cfg["phase7"]["water"]["seed"]
    parts = []
    e = pd.read_csv(td / "phase7_water_deltas.csv.gz")
    parts.append(e[e["config"] == "E"].assign(source=f"seed {seed}, unpurged"))
    r = pd.read_csv(td / "phase8_res_water_deltas.csv.gz")
    parts.append(r[r["config"].isin(["E-res", "E-RL"])].assign(source=f"seed {seed}, unpurged"))
    cpath = td / "phase8_conf_water_deltas.csv.gz"
    if cpath.exists():
        c = pd.read_csv(cpath)
        parts.append(c.assign(source="seed 47, purged"))
    return pd.concat(parts, ignore_index=True)


def run(cfg: dict) -> None:
    from src.models import phase7 as p7
    td = cfg["paths"]["tables_dir"]
    evs, bins, w_by = [], [], {}
    for s in cfg["sectors"]:
        df = p7.get_data(cfg, s, "F1")["df"].reset_index(drop=True)
        w_by[s] = df["water_vol_to_24h"].to_numpy(float)
        ev = events(df).assign(sector=s)
        ref, n_ref = reference(df)
        evs.append(ev)
        bins.append(bins_table(ev, ref, n_ref, s))
    ev, bt = pd.concat(evs, ignore_index=True), pd.concat(bins, ignore_index=True)
    dl = load_deltas(cfg)
    pr = pd.concat([predicted(g.drop(columns="source"), w_by).assign(source=src) for src, g in dl.groupby("source")],
                   ignore_index=True)
    cmp = compare(bt, pr.drop(columns="source")).merge(pr[["config", "sector", "minutes", "source"]],
                                                        on=["config", "sector", "minutes"], how="left")
    ev.to_csv(td / "phase8_irrigation_events.csv", index=False)
    bt.to_csv(td / "phase8_irrigation_bins.csv", index=False)
    cmp.to_csv(td / "phase8_irrigation_compare.csv", index=False)
    pr.to_csv(td / "phase8_irrigation_predicted.csv", index=False)
    flags = cmp[(cmp["flag (all rows)"] != "") | (cmp["flag (no planned water)"] != "")]
    counts = ev.groupby("sector").agg(events=("t0", "size"), used=("used", "sum")).reset_index()
    md = ["# Observed irrigation response: plausibility check (P8-D25)", "",
          "**A plausibility check, not a validation of a causal effect.** The observed change mixes the event with "
          "other irrigation in the same 24-h window, weather and the daily cycle. Definitions: P8-D25 "
          "(`reports/PHASE8_PLAN.md` §1c) and the docstring of `src/evaluation/phase8_irrigation.py`.", "",
          "## Events per sector", "", df_to_markdown(counts), "",
          "## Observed change per bin of V (% VWC)", "", df_to_markdown(bt), "",
          "## Predicted vs observed, compared bins only", "", df_to_markdown(cmp), "",
          f"## Flags ({len(flags)})", "", df_to_markdown(flags) if len(flags) else "none", ""]
    (td / "phase8_irrigation.md").write_text("\n".join(md), encoding="utf-8")
    print(f"events: {len(ev)} ({int(ev['used'].sum())} used); compared rows: {len(cmp)}; flagged: {len(flags)}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase8.yaml")
    a = ap.parse_args(argv)
    run(load_config(a.config))


if __name__ == "__main__":
    main()
