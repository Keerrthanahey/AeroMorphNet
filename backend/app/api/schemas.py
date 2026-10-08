"""Schema contract endpoints.

The ML/Software side and the ANSYS modelling side share `schemas/` as the single
source of truth. These endpoints expose that contract over HTTP so a remote
pipeline can self-validate before exchanging files.
"""

from fastapi import APIRouter, HTTPException

from app.core.schemas import DESIGN, OPTIMIZATION_RESULT, SIMULATION_RESULT, get_schema, validation_errors

router = APIRouter(prefix="/api/schemas", tags=["schemas"])


@router.get("")
def list_schemas() -> dict:
    return {"schemas": [DESIGN, SIMULATION_RESULT, OPTIMIZATION_RESULT]}


@router.get("/{name}")
def read_schema(name: str) -> dict:
    if name not in {DESIGN, SIMULATION_RESULT, OPTIMIZATION_RESULT}:
        raise HTTPException(status_code=404, detail=f"Unknown schema '{name}'")
    return get_schema(name)


@router.post("/validate/{name}")
def validate(name: str, payload: dict) -> dict:
    if name not in {DESIGN, SIMULATION_RESULT, OPTIMIZATION_RESULT}:
        raise HTTPException(status_code=404, detail=f"Unknown schema '{name}'")
    errors = validation_errors(name, payload)
    return {"valid": not errors, "errors": errors}
