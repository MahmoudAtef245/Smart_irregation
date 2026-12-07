"""Adamo et al.'s per-sector model (XGBoost + monotone water constraint) and the persistence floor."""
from __future__ import annotations

import numpy as np
import pandas as pd
from xgboost import XGBRegressor


def make_adamo(cfg: dict, features: list[str], seed: int, monotone: bool = True) -> XGBRegressor:
    """XGBoost regressor with the paper's monotone constraint (+1) on the decision variable (p. 10, A-05)."""
    params = dict(cfg["adamo_xgb"])
    if monotone:
        params["monotone_constraints"] = tuple(1 if f == "water_vol_to_24h" else 0 for f in features)
    return XGBRegressor(random_state=seed, **params)


def persistence(df: pd.DataFrame) -> np.ndarray:
    """Persistence: moisture in 24 h = moisture now (class in 24 h = class now follows from it)."""
    return df["soil_moisture"].to_numpy(dtype=float)


def water_pdp(model, X: pd.DataFrame, grid: np.ndarray, col: str = "water_vol_to_24h") -> np.ndarray:
    """Partial dependence: mean prediction over the rows of X with ``col`` set to each grid value."""
    out = []
    Xc = X.copy()
    for v in grid:
        Xc[col] = v
        out.append(float(np.mean(model.predict(Xc))))
    return np.asarray(out)
