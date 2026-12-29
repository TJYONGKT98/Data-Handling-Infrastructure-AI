"""Pooled ridge forecaster: standardise -> linear model -> next-quarter growth. NumPy only."""
import math

import numpy as np

from .preprocessing import FEATURE_ORDER

ARCHITECTURE_ID = "ridge-pooled-growth-v1"


def audit(params: dict) -> dict:
    """Checks model.json BEFORE it is served. report['ok'] is False on any problem."""
    problems = []
    if params.get("architecture") != ARCHITECTURE_ID:
        problems.append(f"architecture {params.get('architecture')} != {ARCHITECTURE_ID}")
    if params.get("feature_order") != FEATURE_ORDER:
        problems.append(f"feature order {params.get('feature_order')} != {FEATURE_ORDER}")
    k = len(FEATURE_ORDER)
    for key in ("mean", "scale", "coef"):
        if len(params.get(key, [])) != k:
            problems.append(f"{key} has {len(params.get(key, []))} values, expected {k}")
    values = list(params.get("mean", [])) + list(params.get("scale", [])) + list(params.get("coef", [])) + [params.get("intercept", float("nan"))]
    bad = sum(1 for v in values if not math.isfinite(float(v)))
    if bad:
        problems.append(f"{bad} parameters are NaN/Inf")
    if any(float(s) <= 0 for s in params.get("scale", [])):
        problems.append("a feature scale is zero or negative")
    return {"ok": not problems, "n_coefficients": len(params.get("coef", [])), "problems": problems}


class RidgeForecaster:
    def __init__(self, params: dict):
        self.mean = np.asarray(params["mean"], dtype=np.float64)
        self.scale = np.asarray(params["scale"], dtype=np.float64)
        self.coef = np.asarray(params["coef"], dtype=np.float64)
        self.intercept = float(params["intercept"])

    def predict_growth(self, X) -> np.ndarray:
        X = np.asarray(X, dtype=np.float64)
        return ((X - self.mean) / self.scale) @ self.coef + self.intercept
