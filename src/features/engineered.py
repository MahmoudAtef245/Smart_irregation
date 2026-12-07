"""F1 engineered features (D-20): past-only history of moisture, water, clock and weather.

Every feature of bin t uses grid bins <= t only. Weather comes from the 1-h-lagged series (A-14),
so it depends on hours <= t. All inputs are node-measurable (moisture, controller water, clock,
air temperature, radiation, rain), so the same columns serve F1 and the deployable F2 (R-06).

Outputs data/processed/trackM_eng_sector{s}.csv (ts + features) for the Track M rows.

Usage:
    python -m src.features.engineered --config configs/phase2.yaml
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from src.data.load import load_merged
from src.utils import load_config

ENG_FEATURES = [
    "sm_lag_1h", "sm_lag_3h", "sm_lag_6h", "sm_lag_24h",
    "sm_diff_1h", "sm_diff_6h", "sm_diff_24h",
    "sm_mean_6h", "sm_mean_24h", "sm_min_24h", "sm_max_24h", "sm_trend_6h",
    "hours_since_irrigation", "water_vol_past_24h",
    "hour_sin", "hour_cos", "doy_sin", "doy_cos",
    "temp_mean_24h", "radiation_mean_24h", "rain_mean_24h",
]


def build_engineered(grid: pd.DataFrame, moisture: pd.Series, sector: int, cfg: dict) -> pd.DataFrame:
    """Engineered features for every bin of a gap-free 10-min grid.

    Args:
        grid: merged table on the grid (load_merged), with weather and irrigation minutes.
        moisture: cleaned moisture on the same grid (NaN = no valid reading).
        sector: sector number (flow rate).
        cfg: config with sampling_minutes, weather_lag_minutes, flow_rate, engineered settings.
    """
    e = cfg["engineered"]
    step = cfg["sampling_minutes"]
    per_h = 60 // step
    m = moisture.reindex(grid.index).astype(float)
    last = m.ffill(limit=int(e["lag_carry_hours"] * per_h))        # last reading, at most this old
    f = pd.DataFrame(index=grid.index)
    for h in (1, 3, 6, 24):
        f[f"sm_lag_{h}h"] = last.shift(h * per_h)
    for h in (1, 6, 24):
        f[f"sm_diff_{h}h"] = m - f[f"sm_lag_{h}h"]
    f["sm_mean_6h"] = m.rolling(6 * per_h, min_periods=1).mean()
    f["sm_mean_24h"] = m.rolling(24 * per_h, min_periods=e["min_readings_24h"]).mean()
    f["sm_min_24h"] = m.rolling(24 * per_h, min_periods=e["min_readings_24h"]).min()
    f["sm_max_24h"] = m.rolling(24 * per_h, min_periods=e["min_readings_24h"]).max()
    recent = m.rolling(3 * per_h, min_periods=1).mean()
    earlier = m.shift(3 * per_h).rolling(3 * per_h, min_periods=1).mean()
    f["sm_trend_6h"] = (recent - earlier) / 3.0                     # % VWC per hour

    litres = grid["irrigation_duration_minutes"].fillna(0.0) * cfg["flow_rate"][sector]
    t_idx = pd.Series(grid.index, index=grid.index)
    last_irr = t_idx.where(litres > 0).ffill()
    hsi = (t_idx - last_irr).dt.total_seconds() / 3600
    f["hours_since_irrigation"] = hsi.fillna(e["hours_since_cap"]).clip(upper=e["hours_since_cap"])
    f["water_vol_past_24h"] = litres.rolling(24 * per_h, min_periods=24 * per_h).sum()

    hour = grid.index.hour + grid.index.minute / 60
    f["hour_sin"], f["hour_cos"] = np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)
    doy = grid.index.day_of_year
    f["doy_sin"], f["doy_cos"] = np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25)

    lag = cfg["weather_lag_minutes"] // step
    for col, name in (("weather_temp", "temp_mean_24h"), ("weather_radiation", "radiation_mean_24h"),
                      ("weather_rain", "rain_mean_24h")):
        f[name] = grid[col].shift(lag).rolling(24 * per_h, min_periods=per_h).mean()
    return f[ENG_FEATURES]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    from src.data.split import load_trackm
    from src.evaluation.water_effect import cleaned_moisture
    for s in cfg["sectors"]:
        g = load_merged(cfg, s)
        f = build_engineered(g, cleaned_moisture(cfg, s), s, cfg)
        rows = load_trackm(cfg, s)[["ts"]]
        out = rows.merge(f, left_on="ts", right_index=True, how="left")
        out.to_csv(cfg["paths"]["processed_dir"] / f"trackM_eng_sector{s}.csv", index=False)
        print(s, len(out), out[ENG_FEATURES].isna().mean().round(3).to_dict())


if __name__ == "__main__":
    main()
