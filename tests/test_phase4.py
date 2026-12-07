"""Phase 4 safeguards: identical outer folds to Phase 1 L0/L1 (paired comparison), past-only Track R F1 features,
inner folds inside the outer training rows (R-43)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.data.load import load_published
from src.features.engineered import ENG_FEATURES
from src.models import phase4
from src.utils import load_config

CFG = load_config("configs/phase4.yaml")


def test_outer_folds_match_phase1() -> None:
    """Row counts and time ranges of every outer fold equal the saved Phase 1 L0 and L1 folds."""
    ref = pd.read_csv(CFG["paths"]["splits_dir"] / "ladder_cv_folds.csv", parse_dates=["test_from", "test_to"])
    for level, purge in (("L0", False), ("L1", True)):
        for s in (3, 5):
            data = phase4.track_r_data(CFG, s, "F0")
            for seed in (42, 46):
                r = ref[(ref.level == level) & (ref.sector == s) & (ref.seed == seed)].sort_values("fold")
                for (tr, te), row in zip(phase4.outer_folds(CFG, data, seed, purge), r.itertuples()):
                    assert len(tr) == row.train_rows and len(te) == row.test_rows
                    assert data["ts"].iloc[te].min() == row.test_from and data["ts"].iloc[te].max() == row.test_to


def test_track_r_f1_past_only() -> None:
    """Changing every published value after a cut time leaves the F1 features of earlier rows unchanged."""
    s = 3
    d = load_published(CFG, s)
    cut = d["ts"].iloc[len(d) // 2]
    base = phase4.track_r_engineered(CFG, s, d)
    d2 = d.copy()
    late = d2["ts"] > cut
    for c in ("soil_moisture", "weather_temp", "weather_radiation", "weather_rain", "irrigation_duration_minutes"):
        d2.loc[late, c] = d2.loc[late, c] * 3 + 7
    alt = phase4.track_r_engineered(CFG, s, d2)
    early = (~late).to_numpy()
    pd.testing.assert_frame_equal(base.loc[early, ENG_FEATURES], alt.loc[early, ENG_FEATURES])


def test_inner_folds_inside_outer_training() -> None:
    data = phase4.track_r_data(CFG, 3, "F0")
    tr, te = phase4.outer_folds(CFG, data, 42, False)[0]
    for itr, iva in phase4.inner_folds(CFG, data, tr, 42, purge=True):
        assert set(itr) <= set(tr) and set(iva) <= set(tr)
        assert not set(itr) & set(iva)
        assert not set(iva) & set(te)
