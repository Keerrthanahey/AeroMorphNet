"""ANSYS integration endpoints."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/ansys", tags=["ansys"])


@router.get("/status")
def ansys_status():
    """Check ANSYS availability."""
    return {
        "fluent_available": False,
        "mechanical_available": False,
        "message": "ANSYS integration requires licensed software",
        "file_exchange_available": True,
    }


@router.post("/import-results")
def import_ansys_results(result: dict):
    """Import ANSYS results."""
    return {"result_id": "ans_1", "imported": True}
