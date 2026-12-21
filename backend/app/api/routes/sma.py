"""SMA configuration routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import SMAConfiguration
from app.schemas import SMAConfigCreate, SMAEstimateRequest
from app.services.sma import SMAConfig, actuation_energy_estimate, validate_sma

router = APIRouter(prefix="/api/v1/sma", tags=["sma"])


def _serialize(c: SMAConfiguration) -> dict:
    return {
        "id": c.id,
        "label": c.label,
        "number_of_actuators": c.number_of_actuators,
        "SMA_x_position": c.SMA_x_position,
        "SMA_y_position": c.SMA_y_position,
        "SMA_activation": c.SMA_activation,
        "SMA_displacement": c.SMA_displacement,
        "material": c.material,
        "notes": c.notes,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


@router.post("/configurations", status_code=201)
def create_configuration(payload: SMAConfigCreate, db: Session = Depends(get_db)) -> dict:
    cfg = SMAConfig(
        number_of_actuators=payload.number_of_actuators,
        span_position=payload.SMA_y_position,
        chord_position=payload.SMA_x_position,
        orientation_deg=payload.orientation_deg,
        activation_temperature_C=payload.activation_temperature_C,
        applied_strain=payload.applied_strain,
        material=payload.material,
    )
    ok, errors = validate_sma(cfg)
    if not ok:
        raise HTTPException(status_code=422, detail={"errors": errors})

    c = SMAConfiguration(
        label=payload.label,
        number_of_actuators=payload.number_of_actuators,
        SMA_x_position=payload.SMA_x_position,
        SMA_y_position=payload.SMA_y_position,
        SMA_activation=payload.SMA_activation,
        SMA_displacement=payload.SMA_displacement,
        material=payload.material,
        notes=payload.notes,
    )
    db.add(c)
    db.commit()
    db.refresh(c)

    estimate = actuation_energy_estimate(cfg, displacement_m=payload.SMA_displacement)
    return {"configuration": _serialize(c), "actuation_estimate": estimate}


@router.get("/configurations")
def list_configurations(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(SMAConfiguration).order_by(SMAConfiguration.created_at.desc())
    return {"items": [_serialize(c) for c in q.offset(skip).limit(limit).all()], "total": q.count()}


@router.get("/configurations/{configuration_id}")
def get_configuration(configuration_id: str, db: Session = Depends(get_db)) -> dict:
    c = db.query(SMAConfiguration).filter(SMAConfiguration.id == configuration_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="SMA configuration not found")
    return _serialize(c)


@router.post("/estimate")
def estimate(payload: SMAEstimateRequest) -> dict:
    """Stateless reduced-order actuation estimate (no persistence)."""
    cfg = SMAConfig(
        number_of_actuators=payload.number_of_actuators,
        activation_temperature_C=payload.activation_temperature_C,
        applied_strain=payload.applied_strain,
        material=payload.material,
    )
    ok, errors = validate_sma(cfg)
    if not ok:
        raise HTTPException(status_code=422, detail={"errors": errors})
    estimate = actuation_energy_estimate(cfg, displacement_m=payload.SMA_displacement)
    return {"configuration": cfg.__dict__, "actuation_estimate": estimate}
