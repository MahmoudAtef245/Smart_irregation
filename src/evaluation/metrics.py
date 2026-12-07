"""The single metric implementation shared by every model and phase (CLAUDE.md rule 4)."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, mean_squared_error, r2_score

from src.features.trackm import agronomic_class

METRICS = ["MAE", "RMSE", "R2", "F1_macro", "Accuracy", "max_abs_err", "bias", "n"]


def regression_and_class_metrics(y_true: np.ndarray, y_pred: np.ndarray, th: dict[str, float]) -> dict[str, float]:
    """MAE, RMSE, R², macro-F1, accuracy, max |error|, bias (mean of pred - true), n.

    Classes come from mapping both the true and the predicted moisture onto the paper's
    five agronomic classes with the sector's Table-2 thresholds (A-08). Macro-F1 averages
    over the classes present in y_true or y_pred.
    """
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    n = len(yt)
    if n == 0:
        return {k: np.nan for k in METRICS[:-1]} | {"n": 0}
    ct, cp = agronomic_class(yt, th), agronomic_class(yp, th)
    err = yp - yt
    return {
        "MAE": float(mean_absolute_error(yt, yp)),
        "RMSE": float(np.sqrt(mean_squared_error(yt, yp))),
        "R2": float(r2_score(yt, yp)) if n > 1 and np.var(yt) > 0 else np.nan,
        "F1_macro": float(f1_score(ct, cp, average="macro", labels=np.union1d(ct, cp), zero_division=0)),
        "Accuracy": float(accuracy_score(ct, cp)),
        "max_abs_err": float(np.max(np.abs(err))),
        "bias": float(np.mean(err)),
        "n": n,
    }


def mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Mean absolute percentage error (%) of the moisture prediction.

    Used only where the true moisture is far from zero (Track M readings are >= the 5 % VWC fault floor, A-19).
    """
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    return float(np.mean(np.abs(yp - yt) / np.abs(yt)) * 100.0) if len(yt) else float("nan")
