"""End-to-end check: dataset -> train -> predict -> optimize, printing real outputs."""

import json

from app.services.ml_sma_service import MLSMAService

svc = MLSMAService()

print("== generate dataset ==")
gen = svc.generate_dataset(n_samples=1500, seed=42)
print(json.dumps({k: gen[k] for k in ("rows", "path")}, indent=2))

print("== train ==")
status = svc.train(seed=42)
print("status:", status["status"], "| dataset_size:", status["dataset_size"])
print("best_per_target:", json.dumps(status["best_per_target"], indent=2))

print("== predict (cruise) ==")
features = {
    "flight_mode": "cruise",
    "angle_of_attack": 3.0,
    "airspeed": 120.0,
    "air_density": 0.909,
    "leading_edge_radius": 0.012,
    "wedge_angle": 10.0,
    "max_thickness": 0.12,
    "max_thickness_location": 0.3,
    "max_camber": 0.03,
    "max_camber_location": 0.4,
    "trailing_edge_angle": 12.0,
    "trailing_edge_thickness": 0.002,
    "electrical_current": 1.5,
    "actuation_voltage": 24.0,
    "actuation_time": 2.0,
    "SMA_temperature": 70.0,
    "actuator_length": 0.1,
    "actuator_diameter": 0.0005,
    "Youngs_modulus": 110e9,
    "Poissons_ratio": 0.33,
    "skin_thickness": 0.002,
}
print(json.dumps(svc.predict(features), indent=2))

print("== optimize (cruise, 10 particles, 5 iterations) ==")
opt = svc.optimize({"flight_mode": "cruise", "n_particles": 10, "n_iterations": 5, "seed": 1})
print(json.dumps(opt["improvement_percent"], indent=2))
print("convergence:", [round(c, 4) for c in opt["convergence"]])
