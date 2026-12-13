"""Tests for the step 7.4 ensemble helpers (no records needed)."""
import numpy as np
import pandas as pd
import pytest

from src.evaluation.phase7_ensemble74 import decide, ensemble_water


def test_decide_all_three_conditions_required() -> None:
    assert decide(1.30, 1.40, 4, 4, True)[0] == "ENS"
    assert decide(1.40, 1.40, 3, 4, True)[0] == "E"      # MAE not lower
    assert decide(1.30, 1.40, 5, 4, True)[0] == "E"      # more losses
    assert decide(1.30, 1.40, 3, 4, False)[0] == "E"     # water check failed


def _deltas(b: list[float], e: list[float]) -> pd.DataFrame:
    n = len(b)
    base = {"sector": [1] * n, "fold": [0] * n, "minutes": [10] * n, "row": list(range(n))}
    return pd.concat([pd.DataFrame(base | {"config": "B", "delta_vwc": b}),
                      pd.DataFrame(base | {"config": "E", "delta_vwc": e})], ignore_index=True)


def test_ensemble_water_is_mean_of_member_deltas() -> None:
    st = ensemble_water(_deltas([0.0, 2.0, 4.0], [2.0, 2.0, 0.0]), 1.1)
    assert np.isclose(st["mean"].iloc[0], 5.0 / 3)
    assert st["share_negative_pct"].iloc[0] == 0.0
    assert np.isclose(st["added_litres"].iloc[0], 11.0)


def test_ensemble_water_refuses_unmatched_rows() -> None:
    d = _deltas([0.1, 0.2], [0.1, 0.2])
    d = d[~((d["config"] == "E") & (d["row"] == 1))]
    with pytest.raises(SystemExit):
        ensemble_water(d, 1.1)
