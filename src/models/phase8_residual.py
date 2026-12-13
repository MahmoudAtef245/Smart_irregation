"""Phase 8, exploratory step 8.1b (P8-D19): ET-Eng-M on the residual of the 24-h moving average.

Model ``E-res`` = configuration E of Phase 7 (monotone Extra Trees, F1, +1 on every decision-water input) trained on
the residual target ``y - o(t)``; the prediction is ``o(t) + model output``. The offset ``o(t)`` is the Persist-24h
prediction of step 8.1 (P8-D03 / P8-D04): ``sm_mean_24h`` at row t, or ``soil_moisture`` at row t where it is
missing. Both columns are F1 inputs at time t, so the offset uses no information after t.

``o(t)`` does not depend on any water input, and the tree part is constrained +1 on the water inputs, so the final
prediction is non-decreasing in ``water_vol_to_24h`` (tested in ``tests/test_phase8_residual.py``).

The configurations ``E-res`` and ``E-res-pg`` are listed in ``configs/phase7.yaml`` (target ``res24``), so the Phase 7
runner, tuning (``phase7.tune7``: same search space, trial count and inner folds as E; inner MAE on the moisture
scale), strict purge, water check and merge are used unchanged; ``phase7.make_model`` returns this class for them.
Labelled exploratory everywhere: proposed after the step 8.1 results were seen.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.models.phase7 import MonoETCandidate
from src.models.zoo import SM

TARGET = "res24"                  # the target name in configs/phase7.yaml
OFFSET_SOURCE = "sm_mean_24h"     # P8-D03: the Persist-24h source column
OFFSET_FALLBACK = SM              # P8-D04: its fallback where the source is missing


def offset(Xraw: pd.DataFrame) -> np.ndarray:
    """o(t): ``sm_mean_24h`` (``soil_moisture`` where missing), exactly the Persist-24h prediction of step 8.1."""
    if OFFSET_SOURCE not in Xraw.columns:
        raise ValueError(f"{OFFSET_SOURCE} is not an input: the residual model needs feature set F1")
    o = Xraw[OFFSET_SOURCE].to_numpy(float).copy()
    miss = ~np.isfinite(o)
    o[miss] = Xraw[OFFSET_FALLBACK].to_numpy(float)[miss]
    if not np.all(np.isfinite(o)):
        raise ValueError(f"{OFFSET_FALLBACK} is missing too where {OFFSET_SOURCE} is missing")
    return o


@dataclass
class ResMonoETCandidate(MonoETCandidate):
    """``MonoETCandidate`` (configuration E) fitted on ``y - o(t)``; predicts ``o(t) + tree output``.

    Same estimator, constraint, native-NaN input view and (optional) sample weights as E; only the target differs.
    """

    def fit(self, Xraw: pd.DataFrame, Xff: pd.DataFrame, y: np.ndarray,
            sample_weight: np.ndarray | None = None) -> "ResMonoETCandidate":
        if self.target != TARGET:
            raise ValueError(f"ResMonoETCandidate needs target {TARGET!r}, got {self.target!r}")
        r = np.asarray(y, dtype=float) - offset(Xraw)
        kw = {} if sample_weight is None else {"sample_weight": np.asarray(sample_weight, dtype=float)}
        with warnings.catch_warnings():                      # the same filter as E's fit
            warnings.simplefilter("ignore", UserWarning)
            self.model = self.build()
            self.model.fit(self._x(Xraw, Xff, self.features), r, **kw)
        return self

    def predict(self, Xraw: pd.DataFrame, Xff: pd.DataFrame) -> np.ndarray:
        """Predicted moisture: o(t) + the tree's residual (% VWC)."""
        return offset(Xraw) + np.asarray(self.model.predict(self._x(Xraw, Xff, self.features)), dtype=float)
