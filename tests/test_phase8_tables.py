"""Phase 8 step 8.1 tables: the pre-registered "beats" rule and the skill score on a synthetic fold table."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.evaluation.phase7_analysis import ALL_METRICS
from src.evaluation.phase8_baselines import CONFIRM, beats_table, sector_means, skill_table


def _frame(model_mae: np.ndarray, base_mae: np.ndarray) -> pd.DataFrame:
    rows = []
    for i, (mx, mb) in enumerate(zip(model_mae, base_mae)):
        seed, fold = 47 + i // 5, i % 5
        for c, v in (("A", mx), ("B", mx), ("E", mx), ("ENS", mx), ("Persist-Last", mb), ("Persist-24h", mb)):
            rows.append({"protocol": CONFIRM, "config": c, "sector": 1, "seed": seed, "fold": fold,
                         **{m: 0.0 for m in ALL_METRICS}, "MAE": v})
    return pd.DataFrame(rows)


def test_beats_needs_both_conditions():
    cfg = {"phase8": {"beats_min_pairs": 20}}
    base = np.full(25, 2.0)
    m20 = np.r_[np.full(20, 1.0), np.full(5, 2.5)]          # 20/25 better, lower mean -> beats
    b = beats_table(_frame(m20, base), cfg)
    r = b[(b.model == "E") & (b.baseline == "Persist-Last")].iloc[0]
    assert r["pairs better"] == 20 and r["pairs"] == 25 and r["beats"]
    m19 = np.r_[np.full(19, 1.0), np.full(6, 2.1)]          # 19/25 -> no
    assert not beats_table(_frame(m19, base), cfg)["beats"].any()
    mties = np.r_[np.full(20, 2.0), np.full(5, 1.0)]        # ties are not "better"
    assert not beats_table(_frame(mties, base), cfg)["beats"].any()
    mhigh = np.r_[np.full(21, 1.9), np.full(4, 9.0)]        # 21/25 better but higher mean -> no
    assert not beats_table(_frame(mhigh, base), cfg)["beats"].any()


def test_skill_score():
    f = _frame(np.full(25, 1.5), np.full(25, 2.0))
    sk = skill_table(sector_means(f))
    assert np.allclose(sk[sk.config == "E"]["skill"], 0.25)
