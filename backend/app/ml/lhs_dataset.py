"""Latin Hypercube Sampling + physics-informed dataset generation.

Dataset labeled: "Physics-informed synthetic surrogate training dataset"
NO experimental/CFD data fabricated as measurements - clearly synthetic.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from app.ml.flight_modes import FLIGHT_MODES, get_mode
from app.ml.parsec_morphing import compute_aero_coeffs
from app.ml.sma_physics import electrical_energy_j, sma_strain_from_activation


@dataclass
class DatasetMetadata:
    type: str = "Physics-informed synthetic surrogate training dataset"
    method: str = "Latin Hypercube Sampling (LHS)"
    description: str = "Synthetic CFD/FEA-inspired targets from transparent physics-motivated relations; NOT experimental/CFD measurements"
    assumptions_documented: bool = True
    boyd_lagoudas_intended: bool = True
    mindlin_reissner_considered: bool = True
    models_trained: list[str] = None
    num_samples: int = 0
    random_seed: int = 0
    flight_modes: list[str] = None

    def __post_init__(self):
        if self.models_trained is None:
            self.models_trained = ["RandomForestRegressor", "GradientBoostingRegressor", "GaussianProcessRegressor", "MLPRegressor"]
        if self.flight_modes is None:
            self.flight_modes = list(FLIGHT_MODES.keys())


PARSEC_BOUNDS = {
    "leading_edge_radius": (0.005, 0.02),
    "wedge_angle": (5.0, 15.0),
    "max_thickness": (0.08, 0.16),
    "max_thickness_location": (0.25, 0.4),
    "max_camber": (0.01, 0.06),
    "max_camber_location": (0.3, 0.5),
    "trailing_edge_angle": (8.0, 16.0),
    "trailing_edge_thickness": (0.001, 0.004),
}

SMA_BOUNDS = {
    "electrical_current": (0.5, 3.0),
    "actuation_voltage": (12.0, 48.0),
    "actuation_time": (0.5, 5.0),
    "SMA_temperature": (40.0, 95.0),
    "actuator_length": (0.05, 0.15),
    "actuator_diameter": (0.0003, 0.0010),
}

STRUCT_BOUNDS = {
    "Youngs_modulus": (70e9, 200e9),
    "Poissons_ratio": (0.3, 0.35),
    "skin_thickness": (0.001, 0.003),
}

FLIGHT_BOUNDS = {
    "angle_of_attack": (-4.0, 16.0),
    "airspeed": (30.0, 150.0),
    "air_density": (0.8, 1.225),
}


def latin_hypercube(n: int, d: int, rng: np.random.Generator) -> np.ndarray:
    """Latin Hypercube Sampling on [0, 1]^d.

    For each dimension, the unit interval is split into n equal strata; one
    uniform sample is drawn inside each stratum and the strata are randomly
    permuted, so every stratum of every dimension is hit exactly once.
    """
    out = np.empty((n, d))
    for j in range(d):
        strata = (np.arange(n) + rng.random(n)) / n
        out[:, j] = rng.permutation(strata)
    return out


def generate_dataset(n_samples: int = 1500, seed: int = 42,
                     flight_modes: list[str] | None = None,
                     save_path: Path | None = None) -> tuple[pd.DataFrame, DatasetMetadata]:
    if flight_modes is None:
        flight_modes = ["take_off", "cruise", "landing"]
    rng = np.random.default_rng(seed)

    names = (
        list(PARSEC_BOUNDS.keys())
        + list(SMA_BOUNDS.keys())
        + list(STRUCT_BOUNDS.keys())
        + list(FLIGHT_BOUNDS.keys())
    )
    d = len(names)
    lhs = latin_hypercube(n_samples, d, rng)
    # scale
    for i, name in enumerate(names):
        lo, hi = {**PARSEC_BOUNDS, **SMA_BOUNDS, **STRUCT_BOUNDS, **FLIGHT_BOUNDS}[name]
        lhs[:, i] = lo + lhs[:, i] * (hi - lo)

    rows = []
    for i in range(n_samples):
        vals = dict(zip(names, lhs[i]))
        fm = rng.choice(flight_modes)
        mode_cfg = get_mode(fm)
        # override with mode-appropriate defaults where sensible
        aoa = vals["angle_of_attack"]
        if abs(aoa - mode_cfg.angle_of_attack_deg) > 6:
            aoa = mode_cfg.angle_of_attack_deg + rng.normal(0, 2)
        aoa = float(np.clip(aoa, -4, 16))
        aspeed = vals["airspeed"] * (0.8 if fm == "landing" else (1.1 if fm == "take_off" else 1.0))
        aspeed = float(np.clip(aspeed, 30, 150))
        rho = vals["air_density"]
        v = vals["actuation_voltage"]
        cur = vals["electrical_current"]
        t_act = vals["actuation_time"]
        temp = vals["SMA_temperature"]
        length = vals["actuator_length"]
        diam = vals["actuator_diameter"]

        energy = electrical_energy_j(v, cur, t_act)
        # add small thermal variation
        energy *= (1.0 + 0.05 * rng.random())
        strain = sma_strain_from_activation(temp, t_act, 0.035)

        re = (rho * aspeed * 0.15) / 1.8e-5  # rough chord Re
        cl, cd, ld = compute_aero_coeffs(
            aoa, aspeed, rho,
            vals["leading_edge_radius"], vals["wedge_angle"],
            vals["max_thickness"], vals["max_thickness_location"],
            vals["max_camber"], vals["max_camber_location"],
            vals["trailing_edge_angle"], vals["trailing_edge_thickness"],
            re,
        )
        # morphing effect
        ld *= (1.0 + 0.1 * strain * rng.uniform(0.5, 1.2))
        cd = cl / ld if ld > 1e-9 else cd
        cd = max(0.004, cd)

        rows.append({
            "flight_mode": fm,
            "angle_of_attack": aoa,
            "airspeed": aspeed,
            "air_density": rho,
            "leading_edge_radius": vals["leading_edge_radius"],
            "wedge_angle": vals["wedge_angle"],
            "max_thickness": vals["max_thickness"],
            "max_thickness_location": vals["max_thickness_location"],
            "max_camber": vals["max_camber"],
            "max_camber_location": vals["max_camber_location"],
            "trailing_edge_angle": vals["trailing_edge_angle"],
            "trailing_edge_thickness": vals["trailing_edge_thickness"],
            "electrical_current": cur,
            "actuation_voltage": v,
            "actuation_time": t_act,
            "SMA_temperature": temp,
            "SMA_strain": strain,
            "actuator_length": length,
            "actuator_diameter": diam,
            "Youngs_modulus": vals["Youngs_modulus"],
            "Poissons_ratio": vals["Poissons_ratio"],
            "skin_thickness": vals["skin_thickness"],
            "CL": cl,
            "CD": cd,
            "LD": ld,
            "SMA_strain_pred_target": strain,
            "SMA_energy_J": energy,
        })

    df = pd.DataFrame(rows)
    meta = DatasetMetadata(num_samples=len(df), random_seed=seed, flight_modes=flight_modes)
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(save_path, index=False)
        (save_path.with_suffix(".meta.json")).write_text(json.dumps(asdict(meta), indent=2))
    return df, meta
