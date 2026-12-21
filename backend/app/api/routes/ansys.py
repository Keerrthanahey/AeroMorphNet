"""ANSYS file-exchange routes.

ANSYS itself is never required for the platform to run. These endpoints manage
the honest, schema-validated file exchange: write a design for an external
solver, read back a result that a real solver produced, and import a result.
No result is ever fabricated.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.ansys_bridge import exchange
from app.schemas import AnsysExchangeRequest, AnsysImportRequest

router = APIRouter(prefix="/api/v1/ansys", tags=["ansys"])


@router.get("/status")
def ansys_status() -> dict:
    return exchange.status()


@router.post("/exchange", status_code=201)
def create_exchange(payload: AnsysExchangeRequest) -> dict:
    result = exchange.write_design(payload.design)
    if not result.get("ok"):
        raise HTTPException(status_code=422, detail=result.get("errors", "invalid design"))
    return result


@router.get("/exchange/{design_id}")
def get_exchange_result(design_id: str) -> dict:
    return exchange.read_result(design_id)


@router.post("/import")
def import_result(payload: AnsysImportRequest) -> dict:
    result = exchange.import_result(payload.result)
    if not result.get("ok"):
        raise HTTPException(status_code=422, detail=result.get("errors", "invalid result"))
    return result
