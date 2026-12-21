"""Particle Swarm Optimization for SMA energy + L/D."""

from __future__ import annotations

from typing import Any

import numpy as np

from app.ml.surrogate_trainer import FEATURES


OPT_BOUNDS = {
    "angle_of_attack": (-4.0, 16.0),
    "airspeed": (30.0, 150.0),
    "leading_edge_radius": (0.005, 0.02),
    "wedge_angle": (5.0, 15.0),
    "max_thickness": (0.08, 0.16),
    "max_thickness_location": (0.25, 0.4),
    "max_camber": (0.01, 0.06),
    "max_camber_location": (0.3, 0.5),
    "trailing_edge_angle": (8.0, 16.0),
    "trailing_edge_thickness": (0.001, 0.004),
    "electrical_current": (0.5, 3.0),
    "actuation_voltage": (12.0, 48.0),
    "actuation_time": (0.5, 5.0),
    "SMA_temperature": (40.0, 95.0),
    "actuator_length": (0.05, 0.15),
    "actuator_diameter": (0.0003, 0.0010),
}


def run_pso(service, payload: dict[str, Any], mode) -> dict[str, Any]:
    n_particles = payload.get("n_particles", 30)
    n_iter = payload.get("n_iterations", 40)
    w = 0.7
    c1 = 1.5
    c2 = 1.5
    rng = np.random.default_rng(payload.get("seed", 123))

    keys = list(OPT_BOUNDS.keys())
    # fixed
    air_density = payload.get("air_density", mode.air_density_kg_m3)
    Youngs_modulus = payload.get("Youngs_modulus", 110e9)
    Poissons_ratio = payload.get("Poissons_ratio", 0.33)
    skin_thickness = payload.get("skin_thickness", 0.002)

    # init: each particle gets an independent uniform draw per dimension
    keys = list(OPT_BOUNDS.keys())
    lows = np.array([OPT_BOUNDS[k][0] for k in keys])
    highs = np.array([OPT_BOUNDS[k][1] for k in keys])
    pos = rng.uniform(lows, highs, size=(n_particles, len(keys)))

    vel = np.zeros_like(pos)
    pbest_pos = pos.copy()
    pbest_cost = np.full(n_particles, 1e18)
    gbest_pos = pos[0].copy()
    gbest_cost = 1e18
    hist = []

    def cost(x):
        feat = {k: float(x[i]) for i, k in enumerate(keys)}
        feat["air_density"] = float(air_density)
        feat["Youngs_modulus"] = float(Youngs_modulus)
        feat["Poissons_ratio"] = float(Poissons_ratio)
        feat["skin_thickness"] = float(skin_thickness)
        feat["flight_mode"] = mode.name
        # ensure all features
        full = {f: feat.get(f, 0.0) for f in FEATURES}
        pred = service.predict(full)
        ld = pred["predicted_LD"]
        e = pred["predicted_energy"]
        strain = pred["predicted_strain"]
        # minimize (-LD normalized + energy normalized)
        cost_val = -mode.aerodynamic_weight * (ld / 25.0) + mode.energy_weight * (e / 200.0)
        if e > payload.get("max_actuation_energy", 500):
            cost_val += 10.0
        return cost_val, pred

    for it in range(n_iter):
        for i in range(n_particles):
            c, p = cost(pos[i])
            if c < pbest_cost[i]:
                pbest_cost[i] = c
                pbest_pos[i] = pos[i].copy()
            if c < gbest_cost:
                gbest_cost = c
                gbest_pos = pos[i].copy()
            r1 = rng.random(len(keys))
            r2 = rng.random(len(keys))
            vel[i] = w * vel[i] + c1 * r1 * (pbest_pos[i] - pos[i]) + c2 * r2 * (gbest_pos - pos[i])
            pos[i] = pos[i] + vel[i]
            for j, k in enumerate(keys):
                lo, hi = OPT_BOUNDS[k]
                pos[i, j] = np.clip(pos[i, j], lo, hi)
        hist.append(float(gbest_cost))

    # current
    current = payload.get("current_config") or {k: float(np.mean([OPT_BOUNDS[k][0], OPT_BOUNDS[k][1]])) for k in keys}
    current_full = {**{f: current.get(f, 0.0) for f in FEATURES}, "air_density": air_density, "Youngs_modulus": Youngs_modulus, "Poissons_ratio": Poissons_ratio, "skin_thickness": skin_thickness, "flight_mode": mode.name}
    current_pred = service.predict(current_full)
    opt_full = {**{f: float(gbest_pos[i]) for i, f in enumerate(keys)}, "air_density": air_density, "Youngs_modulus": Youngs_modulus, "Poissons_ratio": Poissons_ratio, "skin_thickness": skin_thickness, "flight_mode": mode.name}
    opt_pred = service.predict(opt_full)

    def imp(before, after, minimize=True):
        if before == 0:
            return 0.0
        if minimize:
            return (before - after) / abs(before) * 100.0
        return (after - before) / abs(before) * 100.0

    return {
        "flight_mode": mode.name,
        "current": {"config": current_full, "predicted": current_pred},
        "optimized": {"config": opt_full, "predicted": opt_pred},
        "improvement_percent": {
            "energy_reduction_percent": imp(current_pred["predicted_energy"], opt_pred["predicted_energy"], minimize=True),
            "ld_improvement_percent": imp(current_pred["predicted_LD"], opt_pred["predicted_LD"], minimize=False),
            "strain_change_percent": imp(current_pred["predicted_strain"], opt_pred["predicted_strain"], minimize=True),
            "objective_improvement_percent": imp(current_pred["objective_score"], opt_pred["objective_score"], minimize=False),
        },
        "convergence": hist,
        "model_used": opt_pred.get("model_used"),
    }
