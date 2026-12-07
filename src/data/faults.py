"""Track M soil-moisture cleaning: the paper's steps plus the R-04 fault rule.

Every reading gets exactly one label in ``flag``:
    ok, out_of_range, zero_or_below, below_floor, isolated_drop, spike, flatline_tail
Only ``ok`` readings are used, as inputs and as targets. Nothing is imputed.

Order (each step sees only the readings that survived the previous steps):
    1. paper range filter: < 0 or > 115 -> out_of_range; 100 < x <= 115 -> capped at 100
    2. fault rule: x <= 0 -> zero_or_below
    3. fault rule: 0 < x < floor -> below_floor
    4. paper spike filter: |x - centred rolling median(9)| > 15 -> spike
    5. fault rule: isolated drop (> drop_min between consecutive 10-min bins, back within
       tol of the pre-drop value within 1-2 intervals) -> isolated_drop
       (runs after the spike filter so that a drop *from an artefact peak* is not flagged;
       order fixed after inspecting phase1_fault_rule.png, before any model was trained)
    6. paper trailing flatline: tail after the last window with rolling std > eps -> flatline_tail

Steps 4-6 look at neighbours on both sides. They decide which rows are *kept*; they do not
create feature values. See ASSUMPTIONS A-13.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

FLAGS = ["ok", "out_of_range", "zero_or_below", "below_floor", "spike", "isolated_drop", "flatline_tail"]


def isolated_drops(x: pd.Series, step: pd.Timedelta, drop_min: float, within: int, tol: float) -> pd.Series:
    """Boolean mask of isolated drops in an observed series (index = timestamps, no NaN).

    A reading at t is an isolated drop when the previous reading is exactly one step
    earlier, x[t] < x[prev] - drop_min, and one of the next ``within`` readings, each
    consecutive on the grid, is back within ``tol`` of x[prev].
    """
    ts = x.index.to_series()
    prev_ok = (ts - ts.shift(1)) == step
    drop = prev_ok & ((x - x.shift(1)) < -drop_min)
    recovered = pd.Series(False, index=x.index)
    consecutive = pd.Series(True, index=x.index)
    for k in range(1, within + 1):
        consecutive &= (ts.shift(-k) - ts.shift(-(k - 1))) == step
        recovered |= consecutive & ((x.shift(-k) - x.shift(1)).abs() <= tol)
    return drop & recovered


def clean_moisture(raw: pd.Series, cfg: dict) -> pd.DataFrame:
    """Apply paper cleaning + fault rule to one sector's 10-min moisture series.

    Args:
        raw: soil moisture on the 10-min grid (NaN where no reading).
        cfg: phase-1 config (keys ``paper_cleaning``, ``fault_rule``, ``sampling_minutes``).

    Returns:
        DataFrame indexed like the observed readings with columns ``raw``, ``value``
        (cleaned value, NaN unless flag == 'ok') and ``flag``.
    """
    pc, fr = cfg["paper_cleaning"], cfg["fault_rule"]
    step = pd.Timedelta(minutes=cfg["sampling_minutes"])
    obs = raw.dropna().astype(float)
    out = pd.DataFrame({"raw": obs, "value": obs.copy(), "flag": "ok"}, index=obs.index)

    lo, hi = pc["valid_range"]
    out.loc[(obs < lo) | (obs > hi), "flag"] = "out_of_range"
    out.loc[out["value"] > pc["clip_max"], "value"] = pc["clip_max"]

    ok = out["flag"] == "ok"
    if fr["zero_or_below_is_fault"]:
        out.loc[ok & (out["value"] <= 0), "flag"] = "zero_or_below"
    ok = out["flag"] == "ok"
    out.loc[ok & (out["value"] < fr["floor"]), "flag"] = "below_floor"

    ok = out["flag"] == "ok"
    v = out.loc[ok, "value"]
    med = v.rolling(window=pc["spike_window"], center=True).median()
    spike = (v - med).abs() > pc["spike_threshold"]
    out.loc[spike[spike].index, "flag"] = "spike"

    ok = out["flag"] == "ok"
    v = out.loc[ok, "value"]
    iso = isolated_drops(v, step, fr["isolated_drop_min"], fr["isolated_recover_within"], fr["isolated_recover_tol"])
    out.loc[iso[iso].index, "flag"] = "isolated_drop"

    ok = out["flag"] == "ok"
    v = out.loc[ok, "value"]
    rstd = v.iloc[::-1].rolling(window=pc["flatline_window"]).std()
    varying = rstd[rstd > pc["flatline_std_eps"]]
    if not varying.empty:
        tail = v.index[v.index > varying.index[0]]
        out.loc[tail, "flag"] = "flatline_tail"

    out.loc[out["flag"] != "ok", "value"] = np.nan
    return out


def floor_justification(raw_by_sector: dict[int, pd.Series], cfg: dict) -> pd.DataFrame:
    """Low quantiles of positive readings per sector, to justify the floor (R-04)."""
    recs = []
    for s, raw in raw_by_sector.items():
        lo, hi = cfg["paper_cleaning"]["valid_range"]
        x = raw.dropna()
        pos = x[(x > 0) & (x <= hi)]
        recs.append({
            "sector": s,
            "reference_sector": s in cfg["fault_rule"]["floor_reference_sectors"],
            "n_positive": len(pos),
            "min_positive": pos.min(),
            "q0.001": pos.quantile(0.001),
            "q0.005": pos.quantile(0.005),
            "q0.01": pos.quantile(0.01),
            "n_between_0_and_floor": int(((x > 0) & (x < cfg["fault_rule"]["floor"])).sum()),
            "n_zero_or_below": int((x <= 0).sum()),
        })
    return pd.DataFrame(recs)
