"""Shape Memory Alloy (SMA) actuator configuration and reduced-order estimates.

All quantities returned here are **estimates** from documented analytical
relationships, not FEA results. The wire-based Nitinol model is intentionally
simple; calibrated material data must come from measurable experiments or a
validated constitutive model before design decisions are made.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Assumed Nitinol properties (typical values, NOT measured). Marked as assumptions.
NITINOL_ASSUMPTIONS = {
    "austenite_modulus_GPa": 75.0,
    "martensite_modulus_GPa": 28.0,
    "transformation_temperature_C": (30.0, 70.0),
    "max_recoverable_strain": 0.06,
    "density_kg_m3": 6450.0,
}


@dataclass
class SMAConfig:
    number_of_actuators: int = 1
    # Spanwise / chordwise actuator location, normalised by span / chord.
    span_position: float = 0.5
    chord_position: float = 0.5
    orientation_deg: float = 0.0
    activation_temperature_C: float = 50.0
    applied_strain: float = 0.02
    material: str = "Nitinol"
    assumptions: dict = field(default_factory=dict)


def validate_sma(config: SMAConfig) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not (1 <= config.number_of_actuators <= 32):
        errors.append("number_of_actuators must be in [1, 32]")
    if not (0.0 <= config.span_position <= 1.0):
        errors.append("span_position must be normalised to [0, 1]")
    if not (0.0 <= config.chord_position <= 1.0):
        errors.append("chord_position must be normalised to [0, 1]")
    if not (-90.0 <= config.orientation_deg <= 90.0):
        errors.append("orientation_deg must be in [-90, 90]")
    if not (0.0 <= config.applied_strain <= NITINOL_ASSUMPTIONS["max_recoverable_strain"]):
        errors.append(
            f"applied_strain must be in [0, {NITINOL_ASSUMPTIONS['max_recoverable_strain']}] "
            "(recoverable strain limit)"
        )
    lo, hi = NITINOL_ASSUMPTIONS["transformation_temperature_C"]
    if not (-40.0 <= config.activation_temperature_C <= 200.0):
        errors.append("activation_temperature_C must be in [-40, 200] C")
    return (len(errors) == 0), errors


def actuation_energy_estimate(config: SMAConfig, displacement_m: float, wire_diameter_mm: float = 1.0) -> dict:
    """Reduced-order actuation energy estimate.

    Modelling assumptions (explicitly documented, not FEA):
    * actuation stress is the austenitic Young's modulus times recoverable strain,
    * axial force is stress times wire cross-section,
    * work is force times displacement.
    """
    diameter_m = wire_diameter_mm / 1000.0
    area_m2 = 3.141592653589793 * (diameter_m / 2.0) ** 2
    modulus_pa = NITINOL_ASSUMPTIONS["austenite_modulus_GPa"] * 1e9
    stress_pa = modulus_pa * config.applied_strain
    force_n = stress_pa * area_m2 * config.number_of_actuators
    work_j = force_n * abs(displacement_m)
    return {
        "source": "ESTIMATE",
        "method": "reduced-order SMA wire model (E_austenite * strain; F = sigma*A; W = F*d)",
        "assumptions": {
            **NITINOL_ASSUMPTIONS,
            "wire_diameter_mm": wire_diameter_mm,
            "user_supplied": {
                "applied_strain": config.applied_strain,
                "activation_temperature_C": config.activation_temperature_C,
                "number_of_actuators": config.number_of_actuators,
            },
        },
        "stress_Pa": stress_pa,
        "force_N": force_n,
        "displacement_m": abs(displacement_m),
        "energy_J": work_j,
        "units": {"stress_Pa": "Pa", "force_N": "N", "displacement_m": "m", "energy_J": "J"},
    }
