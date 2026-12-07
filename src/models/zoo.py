"""Phase 2 candidate models: one factory, one search space and one wrapper for every algorithm.

Every candidate predicts the moisture 24 h ahead. Target types (R-19):
    level : the model learns y(t + 24 h) directly
    delta : the model learns Δ = y(t + 24 h) - y(t); the prediction is y(t) + Δ̂
The hybrid (R-21, D-18) is y(t) + a·W + g(x without W), with a fixed from the R-20 event estimate.

Missing values (D-19): the tree models in TREE_NATIVE_NAN get the raw inputs (native NaN
handling); every other model gets the past-only carried-forward view, then a training-median
imputer and a StandardScaler fitted inside the pipeline.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

W = "water_vol_to_24h"
SM = "soil_moisture"

TREE_NATIVE_NAN = {"dtree", "rf", "et", "hgb", "hgb_mono", "xgb", "xgb_mono", "lgbm", "lgbm_mono"}
MONOTONE = {"hgb_mono", "xgb_mono", "lgbm_mono", "adamo_repro"}
DETERMINISTIC = {"linear", "ridge", "lasso", "poly_ridge", "svr", "knn", "hgb", "hgb_mono", "persistence"}

# How each model can be written as MILP constraints (CLAUDE.md Phase 2 column)
MILP: dict[str, tuple[str, str]] = {
    "persistence": ("yes", "constant in W"),
    "adamo_repro": ("yes", "tree ensemble (paper Appendix A)"),
    "linear": ("yes", "linear expression"),
    "ridge": ("yes", "linear expression"),
    "lasso": ("yes", "linear expression"),
    "poly_ridge": ("approx.", "x known at decision time; the W² term needs a piecewise-linear approximation"),
    "dtree": ("yes", "one tree: binary leaf variables"),
    "rf": ("yes", "tree ensemble"),
    "et": ("yes", "tree ensemble"),
    "hgb": ("yes", "tree ensemble"),
    "hgb_mono": ("yes", "tree ensemble"),
    "xgb": ("yes", "tree ensemble"),
    "xgb_mono": ("yes", "tree ensemble"),
    "lgbm": ("yes", "tree ensemble"),
    "lgbm_mono": ("yes", "tree ensemble"),
    "svr": ("no", "RBF kernel is not piecewise linear"),
    "knn": ("no", "nearest-neighbour search is not a fixed linear form"),
    "mlp": ("yes", "ReLU network: big-M constraints per neuron"),
    "hybrid": ("yes", "y(t) + a·W (linear) + g (ridge: linear; HGB: tree ensemble)"),
}


def suggest(trial: Any, algo: str) -> dict[str, Any]:
    """Optuna search space of one algorithm (the same space in every stage and sector)."""
    t = trial
    if algo == "linear":
        return {}
    if algo == "ridge":
        return {"alpha": t.suggest_float("alpha", 1e-3, 1e3, log=True)}
    if algo == "lasso":
        return {"alpha": t.suggest_float("alpha", 1e-4, 10.0, log=True)}
    if algo == "poly_ridge":
        return {"alpha": t.suggest_float("alpha", 1e-2, 1e4, log=True)}
    if algo == "dtree":
        return {"max_depth": t.suggest_int("max_depth", 2, 12),
                "min_samples_leaf": t.suggest_int("min_samples_leaf", 5, 100, log=True)}
    if algo in ("rf", "et"):
        return {"n_estimators": t.suggest_int("n_estimators", 100, 500, step=50),
                "max_depth": t.suggest_int("max_depth", 3, 16),
                "min_samples_leaf": t.suggest_int("min_samples_leaf", 1, 50, log=True),
                "max_features": t.suggest_float("max_features", 0.3, 1.0)}
    if algo in ("hgb", "hgb_mono"):
        return {"learning_rate": t.suggest_float("learning_rate", 0.01, 0.3, log=True),
                "max_iter": t.suggest_int("max_iter", 50, 500, step=25),
                "max_depth": t.suggest_int("max_depth", 2, 8),
                "min_samples_leaf": t.suggest_int("min_samples_leaf", 5, 100, log=True),
                "l2_regularization": t.suggest_float("l2_regularization", 1e-3, 10.0, log=True)}
    if algo in ("xgb", "xgb_mono"):
        return {"n_estimators": t.suggest_int("n_estimators", 50, 600, step=25),
                "max_depth": t.suggest_int("max_depth", 2, 8),
                "learning_rate": t.suggest_float("learning_rate", 0.01, 0.3, log=True),
                "subsample": t.suggest_float("subsample", 0.5, 1.0),
                "colsample_bytree": t.suggest_float("colsample_bytree", 0.5, 1.0),
                "min_child_weight": t.suggest_float("min_child_weight", 1.0, 20.0, log=True),
                "reg_lambda": t.suggest_float("reg_lambda", 1e-3, 10.0, log=True)}
    if algo in ("lgbm", "lgbm_mono"):
        return {"n_estimators": t.suggest_int("n_estimators", 50, 600, step=25),
                "num_leaves": t.suggest_int("num_leaves", 4, 64, log=True),
                "learning_rate": t.suggest_float("learning_rate", 0.01, 0.3, log=True),
                "min_child_samples": t.suggest_int("min_child_samples", 5, 100, log=True),
                "subsample": t.suggest_float("subsample", 0.5, 1.0),
                "colsample_bytree": t.suggest_float("colsample_bytree", 0.5, 1.0),
                "reg_lambda": t.suggest_float("reg_lambda", 1e-3, 10.0, log=True)}
    if algo == "svr":
        return {"C": t.suggest_float("C", 0.1, 100.0, log=True),
                "epsilon": t.suggest_float("epsilon", 0.05, 2.0, log=True),
                "gamma": t.suggest_float("gamma", 1e-3, 1.0, log=True)}
    if algo == "knn":
        return {"n_neighbors": t.suggest_int("n_neighbors", 3, 50, log=True),
                "weights": t.suggest_categorical("weights", ["uniform", "distance"])}
    if algo == "mlp":
        return {"n_layers": t.suggest_int("n_layers", 1, 2),
                "width": t.suggest_int("width", 16, 128, log=True),
                "alpha": t.suggest_float("alpha", 1e-5, 1e-1, log=True),
                "learning_rate_init": t.suggest_float("learning_rate_init", 1e-4, 1e-2, log=True)}
    if algo == "hybrid":
        g = t.suggest_categorical("g", ["ridge", "hgb"])
        if g == "ridge":
            return {"g": g, "alpha": t.suggest_float("alpha", 1e-3, 1e3, log=True)}
        return {"g": g, "learning_rate": t.suggest_float("learning_rate", 0.01, 0.3, log=True),
                "max_iter": t.suggest_int("max_iter", 25, 200, step=25),
                "max_depth": t.suggest_int("max_depth", 1, 3),
                "min_samples_leaf": t.suggest_int("min_samples_leaf", 5, 100, log=True)}
    raise ValueError(algo)


def _scaled(est: Any) -> Pipeline:
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), est)


def make_estimator(algo: str, params: dict[str, Any], features: list[str], seed: int,
                   adamo_params: dict[str, Any] | None = None) -> Any:
    """Build the (unfitted) scikit-learn-compatible estimator of one algorithm."""
    p = dict(params)
    mono = [1 if f == W else 0 for f in features]
    if algo == "linear":
        return _scaled(LinearRegression())
    if algo == "ridge":
        return _scaled(Ridge(alpha=p["alpha"]))
    if algo == "lasso":
        return _scaled(Lasso(alpha=p["alpha"], max_iter=20000, random_state=seed))
    if algo == "poly_ridge":
        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                             PolynomialFeatures(degree=2, include_bias=False), StandardScaler(),
                             Ridge(alpha=p["alpha"]))
    if algo == "dtree":
        return DecisionTreeRegressor(random_state=seed, **p)
    if algo == "rf":
        return RandomForestRegressor(random_state=seed, n_jobs=1, **p)
    if algo == "et":
        return ExtraTreesRegressor(random_state=seed, n_jobs=1, **p)
    if algo in ("hgb", "hgb_mono"):
        return HistGradientBoostingRegressor(random_state=seed, early_stopping=False,
                                             monotonic_cst=mono if algo == "hgb_mono" else None, **p)
    if algo in ("xgb", "xgb_mono", "adamo_repro"):
        from xgboost import XGBRegressor
        q = dict(adamo_params or {}) if algo == "adamo_repro" else dict(p)
        q.pop("n_jobs", None)
        mc = tuple(mono) if algo in ("xgb_mono", "adamo_repro") else None
        return XGBRegressor(random_state=seed, n_jobs=1, tree_method="hist", monotone_constraints=mc, **{
            k: v for k, v in q.items() if k != "tree_method"})
    if algo in ("lgbm", "lgbm_mono"):
        from lightgbm import LGBMRegressor
        return LGBMRegressor(random_state=seed, n_jobs=1, verbose=-1,
                             subsample_freq=1 if p.get("subsample", 1.0) < 1.0 else 0,
                             monotone_constraints=mono if algo == "lgbm_mono" else None, **p)
    if algo == "svr":
        return _scaled(SVR(kernel="rbf", **p))
    if algo == "knn":
        return _scaled(KNeighborsRegressor(**p))
    if algo == "mlp":
        hidden = tuple([p["width"]] * p["n_layers"])
        return _scaled(MLPRegressor(hidden_layer_sizes=hidden, activation="relu", alpha=p["alpha"],
                                    learning_rate_init=p["learning_rate_init"], max_iter=300,
                                    early_stopping=False, random_state=seed))
    raise ValueError(algo)


@dataclass
class Candidate:
    """A fitted-or-not candidate: algorithm + target type + hyperparameters + feature list."""

    algo: str
    target: str                       # "level" | "delta"
    params: dict[str, Any]
    features: list[str]
    seed: int = 42
    a: float = 0.0                    # hybrid water coefficient (R-21)
    adamo_params: dict[str, Any] | None = None
    model: Any = field(default=None, init=False)

    @property
    def native_nan(self) -> bool:
        if self.algo == "hybrid":
            return self.params.get("g") == "hgb"
        return self.algo in TREE_NATIVE_NAN or self.algo == "adamo_repro"

    def _x(self, Xraw: pd.DataFrame, Xff: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
        return (Xraw if self.native_nan else Xff)[cols]

    def fit(self, Xraw: pd.DataFrame, Xff: pd.DataFrame, y: np.ndarray) -> "Candidate":
        """Fit on the moisture target y (level scale); Δ / hybrid residuals are formed here."""
        sm = Xraw[SM].to_numpy(float)
        if self.algo == "persistence":
            return self
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ConvergenceWarning)
            warnings.simplefilter("ignore", UserWarning)
            if self.algo == "hybrid":
                cols = [f for f in self.features if f != W]
                w = Xraw[W].to_numpy(float)
                r = y - sm - self.a * w
                if self.params["g"] == "ridge":
                    self.model = _scaled(Ridge(alpha=self.params["alpha"]))
                else:
                    q = {k: v for k, v in self.params.items() if k != "g"}
                    self.model = HistGradientBoostingRegressor(random_state=self.seed, early_stopping=False, **q)
                self.model.fit(self._x(Xraw, Xff, cols), r)
                return self
            self.model = make_estimator(self.algo, self.params, self.features, self.seed, self.adamo_params)
            yy = y - sm if self.target == "delta" else y
            self.model.fit(self._x(Xraw, Xff, self.features), yy)
        return self

    def predict(self, Xraw: pd.DataFrame, Xff: pd.DataFrame) -> np.ndarray:
        """Predicted moisture at t + 24 h (% VWC)."""
        sm = Xraw[SM].to_numpy(float)
        if self.algo == "persistence":
            return sm.copy()
        if self.algo == "hybrid":
            cols = [f for f in self.features if f != W]
            return sm + self.a * Xraw[W].to_numpy(float) + self.model.predict(self._x(Xraw, Xff, cols))
        out = np.asarray(self.model.predict(self._x(Xraw, Xff, self.features)), dtype=float)
        return sm + out if self.target == "delta" else out
