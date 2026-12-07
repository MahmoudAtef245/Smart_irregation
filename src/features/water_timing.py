"""Stage C water-timing inputs (R-24 C1/C2, D-22): the planned water split by time window and by hour.

With the A-18 timing convention the decision variable ``water_vol_to_24h`` is the planned litres in
bins t + 1 ... t + 144. Here the same litres are split:
    water_vol_0_12h   = bins t + 1  ... t + 72     (tau, tau + 12 h]
    water_vol_12_24h  = bins t + 73 ... t + 144    (tau + 12 h, tau + 24 h]
    wh_k (k = 0..23)  = bins t + 1 + 6k ... t + 6 + 6k   (hour k of the next 24 h)
Like ``water_vol_to_24h`` these are the planned decision (R-09); every other input stays <= t.

Outputs data/processed/trackM_wtime_sector{s}.csv (ts + columns) for the Track M rows.

Usage:
    python -m src.features.water_timing --config configs/phase2.yaml
"""
from __future__ import annotations

import argparse

import pandas as pd

from src.data.load import load_merged
from src.utils import load_config

W012 = "water_vol_0_12h"
W1224 = "water_vol_12_24h"
HOURLY = [f"wh_{k:02d}" for k in range(24)]
WTIME_FEATURES = [W012, W1224] + HOURLY


def forward_sum(litres: pd.Series, start: int, length: int) -> pd.Series:
    """Sum of litres in bins t + start ... t + start + length - 1 (NaN if the window runs off the grid)."""
    fwd = pd.api.indexers.FixedForwardWindowIndexer(window_size=length)
    return litres.shift(-start).rolling(window=fwd, min_periods=length).sum()


def build_water_timing(litres: pd.Series, horizon_bins: int, bins_per_hour: int) -> pd.DataFrame:
    """Window and hourly planned-water columns for every bin of a gap-free grid.

    Args:
        litres: litres applied per grid bin (Track M flow rates).
        horizon_bins: bins in the 24-h horizon (144 for 10-min bins).
        bins_per_hour: grid bins per hour (6).
    """
    half = horizon_bins // 2
    f = pd.DataFrame(index=litres.index)
    f[W012] = forward_sum(litres, 1, half)
    f[W1224] = forward_sum(litres, 1 + half, horizon_bins - half)
    for k, name in enumerate(HOURLY):
        f[name] = forward_sum(litres, 1 + k * bins_per_hour, bins_per_hour)
    return f[WTIME_FEATURES]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="configs/phase2.yaml")
    args = ap.parse_args(argv)
    cfg = load_config(args.config)
    from src.data.split import load_trackm
    step = cfg["sampling_minutes"]
    H = cfg["horizon_hours"] * 60 // step
    for s in cfg["sectors"]:
        g = load_merged(cfg, s)
        litres = g["irrigation_duration_minutes"].fillna(0.0) * cfg["flow_rate"][s]
        f = build_water_timing(litres, H, 60 // step)
        rows = load_trackm(cfg, s)[["ts", "water_vol_to_24h"]]
        out = rows.merge(f, left_on="ts", right_index=True, how="left")
        err_w = float((out[W012] + out[W1224] - out["water_vol_to_24h"]).abs().max())
        err_h = float((out[HOURLY].sum(axis=1) - out["water_vol_to_24h"]).abs().max())
        if max(err_w, err_h) > 1e-6:
            raise ValueError(f"sector {s}: water windows do not sum to water_vol_to_24h ({err_w}, {err_h})")
        out.drop(columns="water_vol_to_24h").to_csv(cfg["paths"]["processed_dir"] / f"trackM_wtime_sector{s}.csv",
                                                     index=False)
        print(s, len(out), "max |sum - W|:", err_w, err_h, "NaN:", int(out[WTIME_FEATURES].isna().sum().sum()))


if __name__ == "__main__":
    main()
