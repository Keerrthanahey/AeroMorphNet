"""Physics-informed SMA actuation and energy relationships.

Formulations are motivated by:
- Electrical energy: E = V * I * t (Joules) with optional efficiency/thermal corrections
- SMA strain: related to temperature/activation and material behavior (Boyd-Lagoudas context)
- All constants documented as assumptions (synthetic dataset only).

NO experimental/CFD values are fabricated here - these are transparent models.
"""

from __future__ import annotations

import math


def electrical_energy_j(voltage_v: float, current_a: float, time_s: float,
                         efficiency: float = 0.85,
                         thermal_loss_factor: float = 1.0) -> float:
    """E = V*I*t with efficiency and optional thermal correction factor."""
    p = voltage_v * current_a  # power W
    e = p * time_s * efficiency * thermal_loss_factor
    return max(0.0, e)


def sma_strain_from_activation(temperature_c: float,
                                actuation_time_s: float,
                                applied_strain: float,
                                transformation_start_c: float = 55.0,
                                transformation_finish_c: float = 75.0,
                                max_recoverable_strain: float = 0.04) -> float:
    """Physics-motivated strain as function of temperature-driven transformation."""
    if temperature_c < transformation_start_c:
        # below transformation, limited strain recovery
        t_factor = max(0.0, temperature_c / transformation_start_c) ** 1.2
    elif temperature_c > transformation_finish_c:
        t_factor = 1.0
    else:
        span = transformation_finish_c - transformation_start_c
        t_factor = (temperature_c - transformation_start_c) / max(span, 1e-6)
    # time dependence (saturation)
    time_factor = 1.0 - math.exp(-actuation_time_s / 1.2)
    strain = min(max_recoverable_strain, applied_strain * t_factor * time_factor)
    return max(0.0, strain)


def sma_force_estimate(strain: float, actuator_diameter_m: float,
                       youngs_pa: float = 70e9) -> float:
    """Rough force estimate (contextual)."""
    area = math.pi * (actuator_diameter_m / 2.0) ** 2
    return strain * youngs_pa * area
