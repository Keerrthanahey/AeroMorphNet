"""Regression metrics and residual diagnostics."""

from __future__ import annotations

import numpy as np


def _safe_r2(y: np.ndarray, p: np.ndarray) -> float:
    ss_res = float(np.sum((y - p) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    if ss_tot == 0:
        return 0.0
    return 1.0 - ss_res / ss_tot


def regression_metrics(Y: np.ndarray, P: np.ndarray, targets: list[str]) -> dict:
    metrics: dict = {"per_target": {}, "overall": {}}
    maes, rmses, r2s = [], [], []
    for j, t in enumerate(targets):
        y, p = Y[:, j], P[:, j]
        mae = float(np.mean(np.abs(y - p)))
        rmse = float(np.sqrt(np.mean((y - p) ** 2)))
        r2 = _safe_r2(y, p)
        resid = y - p
        metrics["per_target"][t] = {
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2,
            "residual_mean": float(np.mean(resid)),
            "residual_std": float(np.std(resid)),
        }
        maes.append(mae)
        rmses.append(rmse)
        r2s.append(r2)
    metrics["overall"] = {
        "MAE": float(np.mean(maes)),
        "RMSE": float(np.mean(rmses)),
        "R2": float(np.mean(r2s)),
        "n_samples": int(Y.shape[0]),
        "n_targets": int(Y.shape[1]),
    }
    return metrics
