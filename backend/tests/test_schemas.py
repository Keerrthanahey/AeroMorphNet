import json
from pathlib import Path

import pytest

from app.core.schemas import DESIGN, OPTIMIZATION_RESULT, SIMULATION_RESULT, validation_errors

SCHEMAS_DIR = Path(__file__).resolve().parents[2] / "schemas"

VALID_DESIGN = {
    "design_id": "design_0001",
    "airfoil": "NACA2411",
    "Z_up": 0.07912,
    "Z_xxup": -0.6448,
    "Z_lo": -0.03379,
    "Z_xxlo": 0.6748,
    "SMA_x_position": 0.4,
    "SMA_y_position": 0.5,
    "SMA_activation": 0.5,
    "SMA_displacement": 0.01,
    "morphing_angle": 3.5,
    "AoA": 4.0,
    "Re": 1000000.0,
    "Mach": 0.15,
}

VALID_RESULT = {
    "design_id": "design_0001",
    "source": "SYNTHETIC",
    "status": "completed",
    "converged": True,
    "timestamp": "2026-10-08T00:00:00Z",
    "CL": 0.5,
    "CD": 0.02,
    "LD": 25.0,
    "validation_level": 1,
}

VALID_OPTIMIZATION = {
    "run_id": "opt_0001",
    "method": "PSO",
    "status": "completed",
    "objective": "max_LD",
    "best_design": VALID_DESIGN,
    "best_fitness": 42.0,
    "created_at": "2026-10-08T00:00:00Z",
}


@pytest.mark.parametrize("name", [DESIGN, SIMULATION_RESULT, OPTIMIZATION_RESULT])
def test_schema_files_are_valid_json_schemas(name):
    raw = json.loads((SCHEMAS_DIR / name).read_text(encoding="utf-8"))
    assert raw["$schema"].endswith("2020-12/schema")
    assert raw["type"] == "object"
    assert "required" in raw


@pytest.mark.parametrize(
    "name,payload",
    [(DESIGN, VALID_DESIGN), (SIMULATION_RESULT, VALID_RESULT), (OPTIMIZATION_RESULT, VALID_OPTIMIZATION)],
)
def test_valid_payloads_pass(name, payload):
    assert validation_errors(name, payload) == []


def test_design_rejects_unknown_field():
    payload = {**VALID_DESIGN, "bogus": 1}
    assert validation_errors(DESIGN, payload)


def test_design_rejects_missing_required_field():
    payload = {k: v for k, v in VALID_DESIGN.items() if k != "SMA_x_position"}
    assert validation_errors(DESIGN, payload)


def test_design_rejects_impossible_airfoil_envelope():
    payload = {**VALID_DESIGN, "Z_up": 9.0}
    assert validation_errors(DESIGN, payload)


def test_result_rejects_fabricated_source_label():
    payload = {**VALID_RESULT, "source": "CFD"}
    assert validation_errors(SIMULATION_RESULT, payload)


def test_result_requires_provenance_fields():
    payload = {k: v for k, v in VALID_RESULT.items() if k not in {"source", "design_id"}}
    errs = validation_errors(SIMULATION_RESULT, payload)
    assert errs


def test_optimization_rejects_unknown_method():
    payload = {**VALID_OPTIMIZATION, "method": "MAGIC"}
    assert validation_errors(OPTIMIZATION_RESULT, payload)
