"""Objective builders that evaluate designs through the real surrogate model.

The optimizer never returns a canned 'optimal' configuration: it evaluates the
supplied inference callable for every particle.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from app.ml.spec import FEATURE_NAMES


def make_surrogate_objective(
    predict: Callable[[dict], dict],
    base_features: dict,
    variables: list[str],
    objective: str = "max_LD",
    weights: dict[str, float] | None = None,
) -> Callable[[np.ndarray], float]:
    """Return an objective function of the optimisation vector.

    Args:
        predict: callable mapping a full feature dict to a prediction dict
            (``{"predictions": {target: value}}``).
        base_features: fixed feature values (flight conditions etc.).
        variables: names of the variables being optimised (subset of FEATURE_NAMES).
        objective: one of ``max_LD``, ``min_CD``, ``min_energy``, ``weighted``.
    """
    idx = [FEATURE_NAMES.index(v) for v in variables]

    def objective_fn(x: np.ndarray) -> float:
        feats = dict(base_features)
        for k, name in enumerate(variables):
            feats[name] = float(x[k])
        preds = predict(feats).get("predictions", {})
        LD = preds.get("LD")
        CD = preds.get("CD")
        energy = preds.get("energy_J")
        if objective == "max_LD":
            return float(LD) if LD is not None else 0.0
        if objective == "min_CD":
            return -float(CD) if CD is not None else 0.0
        if objective == "min_energy":
            return -float(energy) if energy is not None else 0.0
        if objective == "weighted":
            w = weights or {"LD": 1.0, "CD": -1.0, "energy_J": -0.001}
            return float(
                w.get("LD", 0.0) * (LD or 0.0)
                + w.get("CD", 0.0) * (CD or 0.0)
                + w.get("energy_J", 0.0) * (energy or 0.0)
            )
        raise ValueError(f"unknown objective '{objective}'")

    del idx
    return objective_fn


def stress_constraint(predict: Callable[[dict], dict], base_features: dict, variables: list[str], limit_MPa: float):
    def constraint(x: np.ndarray) -> float:
        feats = dict(base_features)
        for k, name in enumerate(variables):
            feats[name] = float(x[k])
        preds = predict(feats).get("predictions", {})
        stress = preds.get("stress_max_MPa")
        if stress is None:
            return 1.0
        return float(limit_MPa - stress)

    return constraint
