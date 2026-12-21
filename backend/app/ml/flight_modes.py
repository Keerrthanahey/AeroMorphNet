"""Flight mode definitions for energy-optimized SMA morphing.

All defaults are configurable assumptions; documented in UI and README.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FlightModeConfig:
    name: str
    description: str
    # operating condition defaults
    angle_of_attack_deg: float
    airspeed_m_s: float
    air_density_kg_m3: float
    # optimization priorities (weights must be normalized by optimizer)
    energy_weight: float
    aerodynamic_weight: float
    lift_weight: float
    controllability_weight: float
    # constraints/preferences
    allow_higher_actuation_energy: bool
    prefer_low_strain: bool
    notes: str


FLIGHT_MODES = {
    "take_off": FlightModeConfig(
        name="take_off",
        description="TAKE-OFF - prioritize lift/controllability; allow higher actuation energy",
        angle_of_attack_deg=10.0,
        airspeed_m_s=55.0,
        air_density_kg_m3=1.225,
        energy_weight=0.25,
        aerodynamic_weight=0.40,
        lift_weight=0.25,
        controllability_weight=0.10,
        allow_higher_actuation_energy=True,
        prefer_low_strain=False,
        notes="Higher AoA acceptable; focus on generating lift for rotation",
    ),
    "cruise": FlightModeConfig(
        name="cruise",
        description="CRUISE - prioritize L/D; strongly penalize unnecessary energy",
        angle_of_attack_deg=3.0,
        airspeed_m_s=120.0,
        air_density_kg_m3=0.909,
        energy_weight=0.45,
        aerodynamic_weight=0.45,
        lift_weight=0.05,
        controllability_weight=0.05,
        allow_higher_actuation_energy=False,
        prefer_low_strain=True,
        notes="Fuel/energy efficient flight; minimize SMA actuation energy",
    ),
    "landing": FlightModeConfig(
        name="landing",
        description="LANDING - prioritize controllability/lift at lower speeds",
        angle_of_attack_deg=12.0,
        airspeed_m_s=40.0,
        air_density_kg_m3=1.225,
        energy_weight=0.30,
        aerodynamic_weight=0.35,
        lift_weight=0.25,
        controllability_weight=0.10,
        allow_higher_actuation_energy=True,
        prefer_low_strain=False,
        notes="High AoA, lower speed; controllability critical",
    ),
}


def get_mode(name: str) -> FlightModeConfig:
    key = name.lower().strip()
    if key not in FLIGHT_MODES:
        raise ValueError(f"Unknown flight_mode '{name}'. Must be one of {list(FLIGHT_MODES)}")
    return FLIGHT_MODES[key]
