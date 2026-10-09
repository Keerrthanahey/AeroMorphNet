"""Synthetic simulation adapter (default local mode).

Runs a documented deterministic reduced-order calculation and labels its output
``SYNTHETIC`` at validation level 0. No external solver is required.
"""

from __future__ import annotations

import math

from app.ml.synthetic import ASPECT_RATIO, OSWALD_EFFICIENCY, _cl_cd, _structural
from app.simulation.base import SimulationAdapter, SimulationResult


def _to_row(design: dict) -> dict:
    return {
        "AoA_deg": float(design.get("AoA", design.get("AoA_deg", 0.0))),
        "Mach": float(design.get("Mach", 0.0)),
        "Z_up": float(design.get("Z_up", 0.08)),
        "Z_xxup": float(design.get("Z_xxup", -0.6)),
        "Z_lo": float(design.get("Z_lo", -0.03)),
        "Z_xxlo": float(design.get("Z_xxlo", 0.6)),
        "SMA_activation": float(design.get("SMA_activation", 0.0)),
        "SMA_displacement": float(design.get("SMA_displacement", 0.0)),
        "morphing_angle_deg": float(design.get("morphing_angle", design.get("morphing_angle_deg", 0.0))),
        "applied_strain": float(design.get("applied_strain", 0.02)),
        "number_of_actuators": int(design.get("number_of_actuators", 1)),
    }


class SyntheticSimulationAdapter(SimulationAdapter):
    name = "SYNTHETIC"
    source = "SYNTHETIC"
    validation_level = 0

    def is_available(self) -> bool:
        return True

    def run(self, design: dict) -> SimulationResult:
        row = _to_row(design)
        cl, cd = _cl_cd(row)
        stress, deform, energy = _structural(row)
        return SimulationResult(
            design_id=str(design.get("design_id", "unknown")),
            source=self.source,
            solver="synthetic-reduced-order",
            status="completed",
            converged=True,
            validation_level=self.validation_level,
            values={
                "CL": cl,
                "CD": cd,
                "LD": cl / cd if cd > 0 else math.nan,
                "stress_max_MPa": stress,
                "deformation_max_mm": deform,
                "energy_J": energy,
                "Re": float(design.get("Re", 0.0)),
            },
            units={
                "CL": "-",
                "CD": "-",
                "LD": "-",
                "stress_max_MPa": "MPa",
                "deformation_max_mm": "mm",
                "energy_J": "J",
            },
            warnings=[
                "SYNTHETIC reduced-order result (validation level 0).",
                "Not validated CFD/FEA; do not use for certification or performance claims.",
            ],
            provenance={
                "method": "thin-airfoil + Prandtl-Glauert + lifting-line drag + beam/SMA estimates",
                "aspect_ratio": ASPECT_RATIO,
                "oswald_efficiency": OSWALD_EFFICIENCY,
                "assumptions": "low-fidelity demonstrator",
            },
        )
