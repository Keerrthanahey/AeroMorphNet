"""PSO engine tests: convergence, determinism, bounds, constraints."""

import numpy as np
import pytest

from app.optimization.pso import run_pso


def test_pso_converges_on_quadratic_bowl():
    res = run_pso(
        lambda x: -float(np.sum((x - 0.3) ** 2)),
        [(0.0, 1.0), (0.0, 1.0)],
        n_particles=25,
        n_iterations=60,
        seed=1,
    )
    assert np.allclose(res.best_position, [0.3, 0.3], atol=0.1)
    assert res.best_score > -0.02
    assert len(res.history) == 61
    assert res.n_evaluations > 0


def test_pso_is_deterministic_for_a_seed():
    a = run_pso(lambda x: -float(np.sum(x**2)), [(0, 1), (0, 1)], seed=5)
    b = run_pso(lambda x: -float(np.sum(x**2)), [(0, 1), (0, 1)], seed=5)
    assert np.allclose(a.best_position, b.best_position)
    assert a.best_score == b.best_score


def test_pso_respects_bounds_and_inequality_constraint():
    res = run_pso(
        lambda x: float(x[0]),
        [(0.0, 1.0)],
        n_particles=15,
        n_iterations=50,
        seed=2,
        constraints=[lambda x: 0.4 - x[0]],
    )
    assert 0.0 <= res.best_position[0] <= 0.4 + 1e-6


def test_pso_rejects_invalid_config():
    with pytest.raises(ValueError):
        run_pso(lambda x: 0.0, [(0, 1)], n_particles=1)
