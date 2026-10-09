"""File-based ANSYS exchange workflow.

Files are exchanged under ``exchange/incoming`` and ``exchange/outgoing``::

    exchange/incoming/design_<id>.json
    exchange/outgoing/design_<id>_result.json

Every payload is validated against the shared JSON schemas. A result is only
accepted when it validates and names a real solver source; the bridge never
invents a successful ANSYS run.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from app.config import get_settings
from app.core.schemas import DESIGN, SIMULATION_RESULT, validation_errors

VALID_SOLVER_SOURCES = {
    "ANSYS_FLUENT",
    "ANSYS_MECHANICAL",
    "XFOIL",
    "SU2",
    "SYNTHETIC",
    "EXPERIMENTAL",
    "SURROGATE",
}


def _design_file(design_id: str) -> Path:
    return get_settings().exchange_incoming / f"design_{design_id}.json"


def _result_file(design_id: str) -> Path:
    return get_settings().exchange_outgoing / f"design_{design_id}_result.json"


def write_design(design: dict) -> dict:
    """Validate and write an incoming design for an external solver."""
    errors = validation_errors(DESIGN, design)
    if errors:
        return {"ok": False, "errors": errors}
    incoming = get_settings().exchange_incoming
    outgoing = get_settings().exchange_outgoing
    incoming.mkdir(parents=True, exist_ok=True)
    outgoing.mkdir(parents=True, exist_ok=True)
    path = _design_file(str(design["design_id"]))
    path.write_text(json.dumps(design, indent=2), encoding="utf-8")
    return {"ok": True, "path": str(path), "waiting_for": str(_result_file(str(design["design_id"])))}


def read_result(design_id: str) -> dict:
    """Read and validate an outgoing result produced by an external solver."""
    path = _result_file(design_id)
    if not path.exists():
        return {"ok": False, "status": "pending", "errors": [f"no result file yet: {path}"]}
    payload = json.loads(path.read_text(encoding="utf-8"))
    errors = validation_errors(SIMULATION_RESULT, payload)
    if errors:
        return {"ok": False, "status": "invalid", "errors": errors}
    source = str(payload.get("source", "")).upper()
    if source not in VALID_SOLVER_SOURCES:
        return {"ok": False, "status": "invalid", "errors": [f"unrecognised solver source '{source}'"]}
    return {"ok": True, "status": "accepted", "result": payload}


def import_result(payload: dict) -> dict:
    """Validate a result payload submitted through the API."""
    errors = validation_errors(SIMULATION_RESULT, payload)
    if errors:
        return {"ok": False, "errors": errors}
    return {"ok": True, "result": payload}


def status() -> dict:
    settings = get_settings()
    settings.exchange_incoming.mkdir(parents=True, exist_ok=True)
    settings.exchange_outgoing.mkdir(parents=True, exist_ok=True)
    return {
        "ansys_bridge_enabled": settings.ansys_bridge_enabled,
        "incoming": str(settings.exchange_incoming),
        "outgoing": str(settings.exchange_outgoing),
        "incoming_files": sorted(p.name for p in settings.exchange_incoming.glob("*.json")),
        "outgoing_files": sorted(p.name for p in settings.exchange_outgoing.glob("*.json")),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
