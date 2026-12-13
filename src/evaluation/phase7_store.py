"""Phase 7 record files (P7-D25): one file per step, read together.

The main file (steps 7.1-7.3) is frozen at ``phase7.frozen_main``; step 7.5 and the purged CV each have their own
file (``phase7.record_files`` in configs/phase7.yaml). Readers here return the records of every file and refuse a
task key that appears twice (within or across files).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.utils import PROJECT_ROOT


def record_files(cfg: dict, existing_only: bool = True) -> dict[str, Path]:
    """Name -> absolute path of every record file (only those that exist, by default)."""
    root = PROJECT_ROOT / cfg["phase7"]["out_dir"]
    out = {k: root / v for k, v in cfg["phase7"]["record_files"].items()}
    return {k: v for k, v in out.items() if v.exists()} if existing_only else out


def read_all(cfg: dict, configs: list[str] | None = None) -> list[dict]:
    """Full records of every record file (optionally only some configurations); keys unique across all files."""
    from src.models.phase7 import read_records
    seen: dict[str, str] = {}
    out: list[dict] = []
    for name, f in record_files(cfg).items():
        recs, bad = read_records(f)
        if bad:
            raise SystemExit(f"{f}: {bad} unreadable lines; repair before analysis")
        for r in recs:
            if r["key"] in seen:
                raise SystemExit(f"task key {r['key']} in both {seen[r['key']]} and {name}")
            seen[r["key"]] = name
            if configs is None or r["config"] in configs:
                out.append(r | {"_store": name})
    return out


def load_all7(cfg: dict) -> pd.DataFrame:
    """``phase7_analysis.load_records7`` over every record file, with the file name in column ``store``."""
    from src.evaluation.phase7_analysis import load_records7
    frames = [load_records7(f).assign(store=name) for name, f in record_files(cfg).items()]
    df = pd.concat(frames, ignore_index=True)
    key = ["config", "sector", "seed", "fold"]
    if df.duplicated(key).any():
        raise SystemExit(f"duplicate tasks across record files: {df[df.duplicated(key)][key].head().values.tolist()}")
    return df
