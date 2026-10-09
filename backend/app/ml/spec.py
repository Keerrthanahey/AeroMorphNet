"""Feature and target schema for the AeroMorphNet surrogate.

Every feature carries a unit, a physically meaningful range, and a flag saying
whether it is required. Targets carry a unit and an availability flag: a target
is only predicted when the training dataset actually contains its labels.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Feature:
    name: str
    unit: str
    low: float
    high: float
    description: str


@dataclass(frozen=True)
class Target:
    name: str
    unit: str
    description: str
    derived: bool = False


FEATURES: list[Feature] = [
    Feature("AoA_deg", "deg", -12.0, 22.0, "freestream angle of attack"),
    Feature("Re", "-", 5.0e4, 2.0e7, "Reynolds number based on chord"),
    Feature("Mach", "-", 0.0, 0.75, "freestream Mach number"),
    Feature("Z_up", "-", 0.0, 0.20, "PARSEC upper crest height (x/c)"),
    Feature("Z_xxup", "-", -2.0, 0.0, "PARSEC upper crest curvature"),
    Feature("Z_lo", "-", -0.20, 0.0, "PARSEC lower crest height (x/c)"),
    Feature("Z_xxlo", "-", 0.0, 2.0, "PARSEC lower crest curvature"),
    Feature("SMA_activation", "-", 0.0, 1.0, "SMA activation fraction"),
    Feature("SMA_displacement", "m", 0.0, 0.05, "SMA actuation displacement"),
    Feature("morphing_angle_deg", "deg", -12.0, 12.0, "effective morphing angle"),
]

TARGETS: list[Target] = [
    Target("CL", "-", "lift coefficient"),
    Target("CD", "-", "drag coefficient"),
    Target("LD", "-", "lift-to-drag ratio", derived=True),
    Target("stress_max_MPa", "MPa", "maximum structural stress (estimate)"),
    Target("deformation_max_mm", "mm", "maximum structural deformation (estimate)"),
    Target("energy_J", "J", "SMA actuation energy (estimate)"),
]

FEATURE_NAMES: list[str] = [f.name for f in FEATURES]
TARGET_NAMES: list[str] = [t.name for t in TARGETS]
DERIVED_TARGETS: set[str] = {t.name for t in TARGETS if t.derived}


def feature_schema() -> dict:
    return {f.name: {"unit": f.unit, "bounds": [f.low, f.high], "description": f.description} for f in FEATURES}


def target_schema() -> dict:
    return {t.name: {"unit": t.unit, "description": t.description, "derived": t.derived} for t in TARGETS}


def bounds_dict() -> dict[str, tuple[float, float]]:
    return {f.name: (f.low, f.high) for f in FEATURES}


def validate_features(values: dict[str, float]) -> list[str]:
    errors: list[str] = []
    for f in FEATURES:
        if f.name not in values:
            errors.append(f"missing required feature '{f.name}'")
            continue
        v = values[f.name]
        if v != v:  # NaN
            errors.append(f"feature '{f.name}' is NaN")
        elif not (f.low <= v <= f.high):
            errors.append(f"feature '{f.name}'={v} outside [{f.low}, {f.high}]")
    return errors
