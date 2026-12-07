"""Track M target and features on the clock-time 10-min grid (R-02, R-05, R-09, R-10).

Time convention: the row labelled ``t`` is the 10-min bin [t, t + 10 min). The forecast is
issued at the end of that bin, the *decision time* tau = t + 10 min.

* Target: the cleaned moisture observation in bin t + 24 h. If that bin is empty, the bin
  10 min earlier, then 10 min later (nearest within +/- one interval; R-02). No match -> NaN.
* Inputs: only bins <= t, except ``water_vol_to_24h``. That column is the *planned* water
  (the decision variable, R-09) over bins t+1 ... t+144, i.e. (tau, tau + 24 h].
* ERA5 weather / soil temperature are hourly values linearly interpolated to minutes, so
  bin t depends on the next full hour. They are taken from bin t - 60 min, which depends
  only on hours <= t (ASSUMPTIONS A-14).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

WEATHER_COLS = [
    "weather_temp", "weather_humidity", "weather_rain", "weather_pressure", "weather_wind_speed",
    "weather_radiation", "soil_temperature_0-7cm", "soil_temperature_7-18cm",
]


def day_period(hour: pd.Series | np.ndarray, edges: list[int]) -> np.ndarray:
    """Four-level diurnal phase. edges = [morning_start, afternoon_start, evening_start, night_start].

    0 = morning, 1 = afternoon, 2 = evening, 3 = night (wraps over midnight).
    """
    h = np.asarray(hour)
    m, a, e, n = edges
    out = np.full(h.shape, 3, dtype=int)
    out[(h >= m) & (h < a)] = 0
    out[(h >= a) & (h < e)] = 1
    out[(h >= e) & (h < n)] = 2
    return out


def agronomic_class(x: pd.Series | np.ndarray, th: dict[str, float]) -> np.ndarray:
    """Class 0-4 (Danger..Saturation) with left-closed intervals (A-08). NaN -> -1."""
    v = np.asarray(x, dtype=float)
    out = np.digitize(v, [th["PWP"], th["MADP"], th["FC"], th["SP"]], right=False)
    out = out.astype(int)
    out[np.isnan(v)] = -1
    return out


def build_target(moisture: pd.Series, horizon_steps: int, tol_steps: int) -> pd.DataFrame:
    """Clock-time target on a regular grid.

    Args:
        moisture: cleaned moisture on a gap-free grid (NaN where no valid reading).
        horizon_steps: steps per horizon (144 for 24 h at 10 min).
        tol_steps: maximum distance, in steps, from t + horizon (1 = +/- one interval).

    Returns:
        DataFrame (same index) with ``target_24h`` and ``target_ts``. Candidate order:
        exact, then -1, +1, -2, +2, ... up to ``tol_steps``.
    """
    idx = moisture.index
    target = pd.Series(np.nan, index=idx)
    target_ts = pd.Series(pd.NaT, index=idx, dtype="datetime64[ns]")
    offsets = [0]
    for k in range(1, tol_steps + 1):
        offsets += [-k, k]
    ts = pd.Series(idx, index=idx)
    for off in offsets:
        cand = moisture.shift(-(horizon_steps + off))
        cand_ts = ts.shift(-(horizon_steps + off))
        fill = target.isna() & cand.notna()
        target[fill] = cand[fill]
        target_ts[fill] = cand_ts[fill]
    return pd.DataFrame({"target_24h": target, "target_ts": target_ts})


def build_features(grid: pd.DataFrame, moisture: pd.Series, sector: int, cfg: dict) -> pd.DataFrame:
    """All Track M columns for every grid bin (rows are filtered later).

    Args:
        grid: merged table on a gap-free 10-min grid (load_merged).
        moisture: cleaned moisture on the same grid (NaN = no valid reading).
        sector: sector number.
        cfg: phase-1 config.
    """
    step_min = cfg["sampling_minutes"]
    H = cfg["horizon_hours"] * 60 // step_min
    P = cfg["past_water_hours"] * 60 // step_min
    lag = cfg["weather_lag_minutes"] // step_min
    th = cfg["thresholds"][sector]

    f = pd.DataFrame(index=grid.index)
    f["soil_moisture"] = moisture.reindex(grid.index)
    lo, hi = cfg["valid_ec"]
    f["ec"] = grid["ec"].where(grid["ec"].between(lo, hi))
    lo, hi = cfg["valid_ph"]
    f["ph"] = grid["ph"].where(grid["ph"].between(lo, hi))
    for c in WEATHER_COLS:
        f[c] = grid[c].shift(lag)
    f["quarter"] = grid.index.quarter
    f["day_period"] = day_period(grid.index.hour, cfg["day_period_edges"])

    litres = grid["irrigation_duration_minutes"].fillna(0.0) * cfg["flow_rate"][sector]
    f["water_vol_past_4h"] = litres.rolling(window=P, min_periods=P).sum()
    fwd = pd.api.indexers.FixedForwardWindowIndexer(window_size=H)
    f["water_vol_to_24h"] = litres.shift(-1).rolling(window=fwd, min_periods=H).sum()

    tgt = build_target(f["soil_moisture"], H, cfg["target_tolerance_intervals"])
    f = f.join(tgt)
    f["target_class"] = agronomic_class(f["target_24h"], th)
    f["current_class"] = agronomic_class(f["soil_moisture"], th)
    f["sector"] = sector
    return f
