"""Reproducible SYNTHETIC dataset generation.

This generator uses documented low-fidelity analytical relationships. It is a
development demonstrator, NOT experimental truth and NOT a substitute for
validated CFD/FEA. Every row is labelled ``source="synthetic"`` and carries the
generation model name and version in the dataset manifest.

Relationships used
------------------
* Lift: thin-airfoil slope ``CL = 2*pi*alpha_eff`` with a Prandtl-Glauert
  compressibility correction ``1/sqrt(1-M^2)``. Camber (``Z_up - Z_lo``) and
  morphing angle shift the zero-lift angle.
* Drag: ``CD = CD0(t) + CL^2/(pi*AR*e) + k_morph*morphing^2``.
* Structural: reduced-order beam/wire estimates labelled as estimates.
* Actuation: same reduced-order SMA wire model used by the SMA service.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from app.ml.spec import FEATURE_NAMES, TARGET_NAMES
from app.services.sma import NITINOL_ASSUMPTIONS

GENERATION_MODEL = "aeromorphnet-synthetic-v1"
SOURCE = "synthetic"

# Fixed (assumed) airframe constants for the demonstrator.
ASPECT_RATIO = 6.0
OSWALD_EFFICIENCY = 0.85
CHORD_M = 1.0
WING_SPAN_M = 6.0


def _cl_cd(row: dict) -> tuple[float, float]:
    alpha_deg = row["AoA_deg"]
    mach = float(np.clip(row["Mach"], 0.0, 0.75))
    camber = row["Z_up"] + row["Z_lo"]  # Z_lo is negative
    morph = row["morphing_angle_deg"]
    sma_disp = row["SMA_displacement"]

    # effective angle in radians, shifted by camber and morphing
    alpha_eff_deg = alpha_deg + 100.0 * camber + 0.6 * morph + 20.0 * sma_disp
    alpha = math.radians(alpha_eff_deg)

    beta = math.sqrt(max(1.0 - mach**2, 1e-3))
    cl = 2.0 * math.pi * alpha / beta
    # cap with a soft stall model to keep data physically plausible
    cl_stall = 1.4
    cl = cl_stall * math.tanh(cl / cl_stall)

    thickness = float(np.clip(row["Z_up"] - row["Z_lo"], 0.04, 0.20))
    cd0 = 0.006 + 0.05 * (thickness - 0.10) ** 2 + 2.0e-4
    cd = cd0 + cl**2 / (math.pi * ASPECT_RATIO * OSWALD_EFFICIENCY) + 1.5e-4 * morph**2
    cd = max(cd, 1.0e-4)
    return cl, cd


def _structural(row: dict) -> tuple[float, float, float]:
    # Reduced-order estimates; explicitly marked ESTIMATE in provenance.
    E_mpa = 70000.0  # aluminium, MPa (assumed)
    strain = 0.6 * row["applied_strain"] + 0.05 * abs(math.radians(row["morphing_angle_deg"]))
    stress = E_mpa * strain  # MPa
    lever = 0.5 * CHORD_M
    deformation_mm = 1000.0 * abs(row["SMA_displacement"]) * (1.0 + abs(row["morphing_angle_deg"]) / 10.0)
    # actuation energy estimate (J)
    diameter_m = 0.001
    area = math.pi * (diameter_m / 2) ** 2
    energy = (
        NITINOL_ASSUMPTIONS["austenite_modulus_GPa"]
        * 1e9
        * row["applied_strain"]
        * area
        * row["number_of_actuators"]
        * abs(row["SMA_displacement"])
    )
    del lever  # kept for clarity of the assumptions above
    return stress, deformation_mm, energy


def generate(n_samples: int = 600, seed: int = 42) -> pd.DataFrame:
    """Generate a deterministic synthetic dataset.

    Args:
        n_samples: number of rows.
        seed: RNG seed for reproducibility.
    """
    rng = np.random.default_rng(seed)

    def u(a: float, b: float, n: int) -> np.ndarray:
        return rng.uniform(a, b, n)

    z_up = u(0.04, 0.14, n_samples)
    z_xxup = u(-1.2, -0.1, n_samples)
    z_lo = -u(0.02, 0.08, n_samples)
    z_xxlo = u(0.1, 1.2, n_samples)

    data = pd.DataFrame(
        {
            "AoA_deg": u(-8.0, 16.0, n_samples),
            "Re": 10 ** u(5.3, 6.8, n_samples),
            "Mach": u(0.02, 0.5, n_samples),
            "Z_up": z_up,
            "Z_xxup": z_xxup,
            "Z_lo": z_lo,
            "Z_xxlo": z_xxlo,
            "SMA_activation": u(0.0, 1.0, n_samples),
            "SMA_displacement": u(0.0, 0.03, n_samples),
            "morphing_angle_deg": u(-6.0, 6.0, n_samples),
        }
    )
    # internal-only columns used by the generator (not part of the feature schema)
    data["applied_strain"] = u(0.005, 0.05, n_samples)
    data["number_of_actuators"] = rng.integers(1, 5, n_samples)

    cls, cds, lds, stresses, deforms, energies = [], [], [], [], [], []
    for row in data.to_dict("records"):
        cl, cd = _cl_cd(row)
        stress, deform, energy = _structural(row)
        cls.append(cl)
        cds.append(cd)
        lds.append(cl / cd if cd > 0 else float("nan"))
        stresses.append(stress)
        deforms.append(deform)
        energies.append(energy)

    data["CL"] = cls
    data["CD"] = cds
    data["LD"] = lds
    data["stress_max_MPa"] = stresses
    data["deformation_max_mm"] = deforms
    data["energy_J"] = energies

    data["source"] = SOURCE
    data["generation_model"] = GENERATION_MODEL
    data["validation_level"] = 0  # analytical / demonstrator
    data = data.drop(columns=["applied_strain", "number_of_actuators"])
    return data[FEATURE_NAMES + TARGET_NAMES + ["source", "generation_model", "validation_level"]]


def manifest(n_samples: int, seed: int) -> dict:
    return {
        "name": "synthetic-demo",
        "source": SOURCE,
        "generation_model": GENERATION_MODEL,
        "n_samples": n_samples,
        "seed": seed,
        "validation_level": 0,
        "units": {name: "dimensionless" for name in FEATURE_NAMES},
        "features": FEATURE_NAMES,
        "targets": TARGET_NAMES,
        "disclaimer": (
            "Synthetic low-fidelity demonstrator data. Not experimental or validated "
            "CFD/FEA data. Do not cite for aerodynamic or structural performance claims."
        ),
    }
