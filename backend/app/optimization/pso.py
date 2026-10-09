"""A dependency-light, reproducible Particle Swarm Optimization implementation.

Standard velocity update::

    v <- w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
    x <- x + v

with velocity clamping, a linearly decreasing inertia weight, optional
inequality constraints (handled by a penalty), and a full convergence history.
The optimizer only reports a model-based *candidate*; it does not claim global
optimality.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

Objective = Callable[[np.ndarray], float]
Constraint = Callable[[np.ndarray], float]  # returns >= 0 when satisfied


@dataclass
class PSOResult:
    best_position: np.ndarray
    best_score: float
    history: list[float]
    n_evaluations: int
    converged_iteration: int


def run_pso(
    objective: Objective,
    bounds: list[tuple[float, float]],
    n_particles: int = 20,
    n_iterations: int = 40,
    seed: int = 42,
    inertia: float = 0.72,
    cognitive: float = 1.49,
    social: float = 1.49,
    inertia_final: float = 0.4,
    constraints: list[Constraint] | None = None,
    penalty: float = 1e4,
) -> PSOResult:
    if n_particles < 2:
        raise ValueError("n_particles must be >= 2")
    if n_iterations < 1:
        raise ValueError("n_iterations must be >= 1")

    rng = np.random.default_rng(seed)
    lower = np.array([b[0] for b in bounds], dtype=float)
    upper = np.array([b[1] for b in bounds], dtype=float)
    dim = len(bounds)
    span = upper - lower

    n_eval = 0
    constraints = constraints or []

    def penalized(x: np.ndarray) -> float:
        nonlocal n_eval
        n_eval += 1
        val = float(objective(x))
        for c in constraints:
            v = float(c(x))
            if v < 0:
                val -= penalty * (-v)
        return val

    x = rng.uniform(lower, upper, size=(n_particles, dim))
    v = rng.uniform(-0.1, 0.1, size=(n_particles, dim)) * span
    vmax = 0.2 * span

    pbest = x.copy()
    pbest_score = np.array([penalized(xi) for xi in x])
    gi = int(np.argmax(pbest_score))
    gbest = pbest[gi].copy()
    gbest_score = float(pbest_score[gi])

    history: list[float] = [gbest_score]
    best_iter = 0

    for it in range(n_iterations):
        w = inertia + (inertia_final - inertia) * (it / max(n_iterations - 1, 1))
        r1 = rng.random((n_particles, dim))
        r2 = rng.random((n_particles, dim))
        v = w * v + cognitive * r1 * (pbest - x) + social * r2 * (gbest - x)
        v = np.clip(v, -vmax, vmax)
        x = np.clip(x + v, lower, upper)

        for i in range(n_particles):
            score = penalized(x[i])
            if score > pbest_score[i]:
                pbest_score[i] = score
                pbest[i] = x[i].copy()
        gi = int(np.argmax(pbest_score))
        if pbest_score[gi] > gbest_score:
            gbest_score = float(pbest_score[gi])
            gbest = pbest[gi].copy()
            best_iter = it + 1
        history.append(gbest_score)

    return PSOResult(
        best_position=gbest,
        best_score=gbest_score,
        history=history,
        n_evaluations=n_eval,
        converged_iteration=best_iter,
    )
