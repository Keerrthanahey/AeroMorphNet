"""PARSEC-inspired parameter mapping for morphing airfoils.

Implements sensitivity relationships used for physics-informed synthetic data.
L/D = CL/CD always enforced.
"""

from __future__ import annotations


def compute_aero_coeffs(aoa_deg: float, airspeed_m_s: float, air_density_kg_m3: float,
                        leading_edge_radius: float, wedge_angle: float,
                        max_thickness: float, max_thickness_location: float,
                        max_camber: float, max_camber_location: float,
                        trailing_edge_angle: float, trailing_edge_thickness: float,
                        reynolds: float) -> tuple[float, float, float]:
    """Physics-informed approximation for CL, CD, L/D."""
    aoa_rad = aoa_deg * 3.14159 / 180.0
    # thin airfoil theory inspired camber lift + thickness effects
    cl = 2.0 * 3.14159 * aoa_rad + 4.0 * max_camber / max(1e-6, max_camber_location) * 0.01
    # thickness increases drag; camber affects
    cl = cl + (max_camber * 5.0) - (abs(max_thickness_location - 0.3) * 0.5)
    cl = max(-0.8, min(1.8, cl))
    # drag: profile + induced-like terms
    cd = 0.008 + 0.02 * max_thickness + 0.0005 * (aoa_deg ** 2) + 0.01 * (wedge_angle / 15.0)
    # Reynolds effect
    cd = cd / (1.0 + 0.1 * ((reynolds / 5e6) ** 0.2))
    cd = max(0.004, min(0.08, cd))
    ld = cl / cd if cd > 1e-9 else 0.0
    return cl, cd, ld
