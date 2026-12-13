"""Phase 8 amendment a / step 8.1b tables: grid comparison and beats on synthetic fold rows."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.evaluation.phase8_81b import beats_summary, ridge_grids
from src.evaluation.phase8_baselines import PURGED, UNPURGED, beats_table


def _rows(config: str, proto: str, mae: float, alpha: float) -> list[dict]:
    return [{"protocol": proto, "config": config, "sector": 1, "seed": sd, "fold": k, "MAE": mae + 0.01 * k,
             "F1_macro": 0.5, "alpha": alpha} for sd in range(42, 47) for k in range(5)]


def test_ridge_grids_edges_and_change():
    fb = pd.DataFrame(_rows("Ridge-Base (13-value grid)", UNPURGED, 2.0, 1e3) + _rows("Ridge-Base", UNPURGED, 1.9, 1e5)
                      + _rows("Ridge-Eng (13-value grid)", UNPURGED, 1.0, 1e-3) + _rows("Ridge-Eng", UNPURGED, 1.0, 1e-3))
    g = ridge_grids(fb).set_index("baseline")
    assert np.isclose(g.loc["Ridge-Base", "MAE change (extended − 13-value)"], -0.1)
    assert g.loc["Ridge-Base", "pairs extended better"] == 25
    assert g.loc["Ridge-Base", "13-value: alpha = 1e3 (upper edge)"] == 25
    assert g.loc["Ridge-Base", "extended: alpha = 1e5 (upper edge)"] == 25
    assert g.loc["Ridge-Eng", "pairs equal"] == 25 and g.loc["Ridge-Eng", "extended: alpha = 1e-3 (lower edge)"] == 25


def test_beats_plan_and_summary():
    cfg = {"phase8": {"beats_min_pairs": 20}}
    f = pd.DataFrame(_rows("E-res", PURGED, 1.0, np.nan) + _rows("Persist-24h", PURGED, 1.2, np.nan))
    be = beats_table(f, cfg, {PURGED: (["E-res"], ["Persist-24h"])}).assign(comparison="x")
    assert be["beats"].tolist() == [True] and be["pairs better"].tolist() == [25]
    rev = beats_table(f, cfg, {PURGED: (["Persist-24h"], ["E-res"])})
    assert rev["beats"].tolist() == [False]
    s = beats_summary(be)
    assert s["beaten"].tolist() == [1] and s["not_beaten"].tolist() == ["—"]
