"""Import smoke check for the ML/SMA pipeline modules."""

import importlib
import sys

MODULES = [
    "app.ml.flight_modes",
    "app.ml.sma_physics",
    "app.ml.parsec_morphing",
    "app.ml.lhs_dataset",
    "app.ml.surrogate_trainer",
    "app.ml.pso_optimizer",
    "app.services.ml_sma_service",
    "app.api.routes.ml_sma",
    "app.main",
]

failed = False
for name in MODULES:
    try:
        importlib.import_module(name)
        print(f"OK    {name}")
    except Exception as exc:  # noqa: BLE001 - report every failure
        failed = True
        print(f"FAIL  {name}: {type(exc).__name__}: {exc}")

sys.exit(1 if failed else 0)
