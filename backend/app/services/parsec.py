"""PARSEC airfoil parameterisation (Sobieczky).

A PARSEC surface is a sum of half-integer power terms::

    z(x) = a1 x^{1/2} + a2 x + a3 x^{3/2} + a4 x^2 + a5 x^{5/2} + a6 x^3

The six coefficients of each surface are fixed by six boundary conditions:

1. leading-edge radius          ``a1 = sqrt(2 * r_le)``
2. crest height                 ``z(x_max) = z_max``
3. zero slope at the crest      ``z'(x_max) = 0``
4. crest curvature              ``z''(x_max) = z_xx_max``
5. trailing-edge height         ``z(1) = z_te``
6. trailing-edge slope          ``z'(1) = z_te_alpha``

This module implements the real linear system; it is not a decorative curve.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

PARSEC_VARIABLES = ("Z_up", "Z_xxup", "Z_lo", "Z_xxlo")

# Bounds for the reduced 4-parameter PARSEC design space used by AeroMorphNet.
PARSEC_BOUNDS: dict[str, tuple[float, float]] = {
    "Z_up": (0.0, 0.20),      # upper crest height, x/c (dimensionless)
    "Z_xxup": (-2.0, 0.0),    # upper crest curvature, dimensionless
    "Z_lo": (-0.20, 0.0),     # lower crest height, x/c
    "Z_xxlo": (0.0, 2.0),     # lower crest curvature, dimensionless
}

# Fixed (non-optimised) PARSEC constants.
DEFAULT_R_LE = 0.008
DEFAULT_X_UP = 0.35
DEFAULT_X_LO = 0.35
DEFAULT_Z_TE = 0.0
DEFAULT_Z_TE_ALPHA = -0.15


@dataclass(frozen=True)
class ParsecSolution:
    r_le: float
    x_max: float
    a: tuple[float, float, float, float, float, float]

    def evaluate(self, x: np.ndarray) -> np.ndarray:
        a1, a2, a3, a4, a5, a6 = self.a
        return (
            a1 * np.sqrt(x)
            + a2 * x
            + a3 * x**1.5
            + a4 * x**2
            + a5 * x**2.5
            + a6 * x**3
        )


def _solve_surface(
    r_le: float,
    x_max: float,
    z_max: float,
    z_xx_max: float,
    z_te: float,
    z_te_alpha: float,
) -> ParsecSolution:
    """Solve the 6x6 PARSEC system for one surface."""
    a1 = float(np.sqrt(2.0 * r_le))
    xm = float(x_max)

    # Unknowns: a2..a6 (a1 is fixed by the leading-edge radius condition).
    matrix = np.array(
        [
            [xm, xm**1.5, xm**2, xm**2.5, xm**3],
            [1.0, 1.5 * xm**0.5, 2.0 * xm, 2.5 * xm**1.5, 3.0 * xm**2],
            [0.0, 0.75 * xm**-0.5, 2.0, 3.75 * xm**0.5, 6.0 * xm],
            [1.0, 1.0, 1.0, 1.0, 1.0],
            [1.0, 1.5, 2.0, 2.5, 3.0],
        ],
        dtype=float,
    )
    rhs = np.array(
        [
            z_max - a1 * np.sqrt(xm),
            -0.5 * a1 * xm**-0.5,
            z_xx_max + 0.25 * a1 * xm**-1.5,
            z_te - a1,
            z_te_alpha - 0.5 * a1,
        ],
        dtype=float,
    )

    a2, a3, a4, a5, a6 = np.linalg.solve(matrix, rhs)
    return ParsecSolution(r_le=r_le, x_max=x_max, a=(a1, float(a2), float(a3), float(a4), float(a5), float(a6)))


def _validate(up: float, xxup: float, lo: float, xxlo: float) -> None:
    for name, value in (("Z_up", up), ("Z_xxup", xxup), ("Z_lo", lo), ("Z_xxlo", xxlo)):
        low, high = PARSEC_BOUNDS[name]
        if not (low <= value <= high):
            raise ValueError(f"{name}={value} outside bounds [{low}, {high}]")


def parsec_geometry(
    Z_up: float,
    Z_xxup: float,
    Z_lo: float,
    Z_xxlo: float,
    *,
    r_le: float = DEFAULT_R_LE,
    x_up: float = DEFAULT_X_UP,
    x_lo: float = DEFAULT_X_LO,
    z_te: float = DEFAULT_Z_TE,
    z_te_alpha: float = DEFAULT_Z_TE_ALPHA,
    n_points: int = 160,
) -> dict:
    """Generate a PARSEC airfoil as upper/lower surface coordinate lists.

    Returns ``{"upper": [(x, z), ...], "lower": [(x, z), ...],
    "coefficients": {...}, "params": {...}}`` with coordinates normalised by chord
    (``x = 0`` at the leading edge, ``x = 1`` at the trailing edge).
    """
    _validate(Z_up, Z_xxup, Z_lo, Z_xxlo)
    if not (0.0 < r_le < 0.05):
        raise ValueError(f"r_le must be in (0, 0.05), got {r_le}")
    if not (0.1 < x_up < 0.9 or 0.1 < x_lo < 0.9):
        raise ValueError("crest positions must be in (0.1, 0.9)")
    if n_points < 20:
        raise ValueError("n_points must be >= 20")

    # Cosine spacing clusters points at the leading and trailing edges.
    beta = np.linspace(0.0, np.pi, n_points)
    x = 0.5 * (1.0 - np.cos(beta))

    upper_sol = _solve_surface(r_le, x_up, Z_up, Z_xxup, z_te, z_te_alpha)
    lower_sol = _solve_surface(r_le, x_lo, Z_lo, Z_xxlo, z_te, z_te_alpha)

    z_upper = upper_sol.evaluate(x)
    z_lower = lower_sol.evaluate(x)

    upper = list(zip(x.tolist(), z_upper.tolist()))
    lower = list(zip(x.tolist(), z_lower.tolist()))

    return {
        "upper": upper,
        "lower": lower,
        "coefficients": {
            "upper": list(upper_sol.a),
            "lower": list(lower_sol.a),
        },
        "params": {
            "Z_up": Z_up,
            "Z_xxup": Z_xxup,
            "Z_lo": Z_lo,
            "Z_xxlo": Z_xxlo,
            "r_le": r_le,
            "x_up": x_up,
            "x_lo": x_lo,
            "z_te": z_te,
            "z_te_alpha": z_te_alpha,
            "chord": 1.0,
        },
    }


def parsec_properties(upper: list[tuple[float, float]], lower: list[tuple[float, float]]) -> dict:
    """Integrate PARSEC surface coordinates into geometric properties."""
    xu = np.array(upper, dtype=float)
    xl = np.array(lower, dtype=float)
    thickness = xu[:, 1] - xl[:, 1]
    camber = 0.5 * (xu[:, 1] + xl[:, 1])

    idx = int(np.argmax(thickness))
    return {
        "max_thickness": float(np.max(thickness)),
        "max_thickness_x": float(xu[idx, 0]),
        "max_camber": float(np.max(np.abs(camber))),
        "max_camber_x": float(xu[int(np.argmax(np.abs(camber))), 0]),
        "trailing_edge_thickness": float(abs(thickness[-1])),
        "close_trailing_edge": bool(abs(xu[-1, 1] - xl[-1, 1]) < 1e-3),
    }


def parsec_valid(upper: list[tuple[float, float]], lower: list[tuple[float, float]]) -> tuple[bool, list[str]]:
    """Check a generated PARSEC geometry is physically sensible."""
    errors: list[str] = []
    xu = np.array(upper, dtype=float)
    xl = np.array(lower, dtype=float)

    if xu.shape[0] != xl.shape[0]:
        errors.append("upper and lower surfaces have different point counts")
        return False, errors

    if np.any(np.diff(xu[:, 0]) < 0):
        errors.append("upper surface x is not monotonic")
    if np.any(np.diff(xl[:, 0]) < 0):
        errors.append("lower surface x is not monotonic")

    if np.any(xu[:, 1] - xl[:, 1] < -1e-4):
        errors.append("self-intersecting: upper drops below lower")

    if xu[0, 1] < xl[0, 1]:
        errors.append("leading edge inverted")

    if np.max(xu[:, 1]) <= 0.0:
        errors.append("upper surface has no positive thickness")

    return (len(errors) == 0), errors
