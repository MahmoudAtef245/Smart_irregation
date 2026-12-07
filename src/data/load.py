"""Read-only loaders for the original dataset (never writes to it)."""
from __future__ import annotations

import pandas as pd

from src.utils import load_yaml


def load_published(cfg: dict, sector: int) -> pd.DataFrame:
    """Published preprocessed table of one sector (Track R input), sorted by time."""
    p = cfg["paths"]["preprocessed_dir"] / f"dataset_zone_{sector}_preprocessed.csv"
    return pd.read_csv(p, parse_dates=["ts"]).sort_values("ts").reset_index(drop=True)


def load_merged(cfg: dict, sector: int) -> pd.DataFrame:
    """Published merged 10-min table of one sector, re-indexed onto a gap-free grid."""
    p = cfg["paths"]["merged_dir"] / f"dataset_zone_{sector}.csv"
    m = pd.read_csv(p, parse_dates=["ts"]).sort_values("ts").set_index("ts")
    grid = pd.date_range(m.index.min(), m.index.max(), freq=f"{cfg['sampling_minutes']}min")
    m = m.reindex(grid)
    m.index.name = "ts"
    m["irrigation_duration_minutes"] = m["irrigation_duration_minutes"].fillna(0.0)
    return m


def load_events(cfg: dict) -> pd.DataFrame:
    """Validated irrigation / fertigation events."""
    p = cfg["paths"]["events_dir"] / "final_irrigation_events.csv"
    return pd.read_csv(p, parse_dates=["start", "end"])


def season_end(cfg: dict, events: pd.DataFrame, sector: int) -> pd.Timestamp:
    """Last validated event end of the sector plus the season margin (option C)."""
    last = events.loc[events["sector"] == sector, "end"].max()
    return last + pd.Timedelta(hours=cfg["season_margin_hours"])


def feature_sets(cfg: dict) -> dict:
    """Feature lists from configs/features.yaml."""
    return load_yaml(cfg["features_config"])
