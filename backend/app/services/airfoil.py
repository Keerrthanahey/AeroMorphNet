"""Airfoil geometry generation and validation."""

import math
from typing import TypedDict

import numpy as np


class NACAProfile(TypedDict):
    """NACA 4-digit profile."""

    upper: list[tuple[float, float]]
    lower: list[tuple[float, float]]


def naca_4digit(digit_code: str, n_points: int = 100) -> NACAProfile:
    """Generate NACA 4-digit airfoil coordinates.

    Args:
        digit_code: 4-digit NACA code (e.g., "0012", "2411")
        n_points: Number of points along chord

    Returns:
        Dictionary with 'upper' and 'lower' surface coordinates
    """
    if len(digit_code) != 4:
        raise ValueError(f"NACA code must be 4 digits, got '{digit_code}'")

    m = int(digit_code[0]) / 100.0  # Maximum camber
    p = int(digit_code[1]) / 10.0  # Position of max camber
    t = int(digit_code[2:]) / 100.0  # Maximum thickness

    # Generate x coordinates
    x = np.linspace(0, 1, n_points)

    # Compute thickness distribution (symmetric about camber line)
    a0 = 0.2969
    a1 = -0.1260
    a2 = -0.3516
    a3 = 0.2843
    a4 = -0.1015

    yt = t / 0.2 * (
        a0 * np.sqrt(x)
        + a1 * x
        + a2 * np.power(x, 2)
        + a3 * np.power(x, 3)
        + a4 * np.power(x, 4)
    )

    # Compute camber line
    yc = np.zeros_like(x)
    dyc_dx = np.zeros_like(x)

    if m > 0 and p > 0:
        # Forward camber section (0 to p)
        idx_fwd = x <= p
        if np.any(idx_fwd):
            xfwd = x[idx_fwd]
            yc[idx_fwd] = (m / p**2) * (2 * p * xfwd - xfwd**2)
            dyc_dx[idx_fwd] = (2 * m / p**2) * (p - xfwd)

        # Aft camber section (p to 1)
        idx_aft = x > p
        if np.any(idx_aft):
            xaft = x[idx_aft]
            yc[idx_aft] = (m / (1 - p) ** 2) * (1 - 2 * p + 2 * p * xaft - xaft**2)
            dyc_dx[idx_aft] = (2 * m / (1 - p) ** 2) * (p - xaft)

    # Compute angle of attack (zero for now)
    theta = np.arctan(dyc_dx)

    # Upper and lower surfaces
    xu = x - yt * np.sin(theta)
    yu = yc + yt * np.cos(theta)

    xl = x + yt * np.sin(theta)
    yl = yc - yt * np.cos(theta)

    # Enforce physical bounds
    xu = np.clip(xu, 0, 1)
    xl = np.clip(xl, 0, 1)

    upper = list(zip(xu.tolist(), yu.tolist()))
    lower = list(zip(xl.tolist(), yl.tolist()))

    return {"upper": upper, "lower": lower}


def parsec_geometry(
    rle: float = 0.008,
    x_up: float = 0.35,
    z_up: float = 0.08,
    x_lo: float = 0.35,
    z_lo: float = -0.03,
    z_xx_up: float = -0.6,
    z_xx_lo: float = 0.6,
    z_te: float = 0.0,
    z_te_alpha: float = -0.15,
    n_points: int = 160,
) -> NACAProfile:
    """Backwards-compatible shim around the real PARSEC solver.

    The authoritative implementation lives in :mod:`app.services.parsec` and
    solves the Sobieczky linear system; this shim keeps the older call
    signature working without duplicating geometry logic.
    """
    from app.services.parsec import parsec_geometry as _parsec_geometry

    return _parsec_geometry(
        z_up,
        z_xx_up,
        z_lo,
        z_xx_lo,
        r_le=rle,
        x_up=x_up,
        x_lo=x_lo,
        z_te=z_te,
        z_te_alpha=z_te_alpha,
        n_points=n_points,
    )


def compute_airfoil_properties(
    upper: list[tuple[float, float]], lower: list[tuple[float, float]]
) -> dict:
    """Compute geometric properties of airfoil.

    Args:
        upper: Upper surface coordinates
        lower: Lower surface coordinates

    Returns:
        Dictionary with thickness, camber, area metrics
    """
    upper_arr = np.array(upper)
    lower_arr = np.array(lower)

    # Chord-normalized thickness
    max_thickness = np.max(upper_arr[:, 1]) - np.min(lower_arr[:, 1])

    # Camber line (average of upper and lower)
    if len(upper_arr) == len(lower_arr):
        camber = (upper_arr[:, 1] + lower_arr[:, 1]) / 2
        max_camber = np.max(np.abs(camber))
    else:
        max_camber = 0.0

    # Leading and trailing edge y-positions
    le_y = (upper_arr[0, 1] + lower_arr[0, 1]) / 2
    te_y = (upper_arr[-1, 1] + lower_arr[-1, 1]) / 2
    te_thickness = upper_arr[-1, 1] - lower_arr[-1, 1]

    return {
        "max_thickness": float(max_thickness),
        "max_camber": float(max_camber),
        "leading_edge_y": float(le_y),
        "trailing_edge_y": float(te_y),
        "trailing_edge_thickness": float(te_thickness),
    }


def validate_airfoil(upper: list[tuple[float, float]], lower: list[tuple[float, float]]) -> dict:
    """Validate airfoil geometry.

    Checks for physical validity: smooth, non-self-intersecting, closed.

    Args:
        upper: Upper surface coordinates
        lower: Lower surface coordinates

    Returns:
        Dictionary with 'valid' bool and 'errors' list
    """
    errors = []

    if not upper or not lower:
        errors.append("Empty coordinate list")
        return {"valid": False, "errors": errors}

    upper_arr = np.array(upper)
    lower_arr = np.array(lower)

    # Check x-monotonicity
    if not np.all(np.diff(upper_arr[:, 0]) >= 0):
        errors.append("Upper surface: x-coordinates not monotonically increasing")

    if not np.all(np.diff(lower_arr[:, 0]) >= 0):
        errors.append("Lower surface: x-coordinates not monotonically increasing")

    # Check closure (leading and trailing edges should connect)
    le_gap = np.linalg.norm(upper_arr[0] - lower_arr[0])
    te_gap = np.linalg.norm(upper_arr[-1] - lower_arr[-1])

    if le_gap > 0.01:
        errors.append(f"Leading edge gap too large: {le_gap:.4f}")

    if te_gap > 0.01:
        errors.append(f"Trailing edge gap too large: {te_gap:.4f}")

    # Check for self-intersection (simple check: upper should be above lower)
    if len(upper_arr) == len(lower_arr):
        thickness = upper_arr[:, 1] - lower_arr[:, 1]
        if np.any(thickness < -0.001):  # Small tolerance
            errors.append("Upper surface crosses below lower surface (self-intersecting)")

    return {"valid": len(errors) == 0, "errors": errors}
