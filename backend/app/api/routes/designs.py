"""Design management routes (create, list, read, update, delete)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Design
from app.schemas import DesignCreate, DesignUpdate

router = APIRouter(prefix="/api/v1/designs", tags=["designs"])


def _serialize(d: Design) -> dict:
    return {
        "id": d.id,
        "design_id": d.design_id,
        "airfoil": d.airfoil,
        "Z_up": d.Z_up,
        "Z_xxup": d.Z_xxup,
        "Z_lo": d.Z_lo,
        "Z_xxlo": d.Z_xxlo,
        "SMA_x_position": d.SMA_x_position,
        "SMA_y_position": d.SMA_y_position,
        "SMA_activation": d.SMA_activation,
        "SMA_displacement": d.SMA_displacement,
        "morphing_angle": d.morphing_angle,
        "AoA": d.AoA,
        "velocity": d.velocity,
        "Re": d.Re,
        "Mach": d.Mach,
        "air_density": d.air_density,
        "source": d.source,
        "validation_level": d.validation_level,
        "notes": d.notes,
        "created_at": d.created_at.isoformat() if d.created_at else None,
    }


@router.post("", status_code=201)
def create_design(payload: DesignCreate, db: Session = Depends(get_db)) -> dict:
    design_id = payload.design_id or f"design_{uuid.uuid4().hex[:12]}"
    if db.query(Design).filter(Design.design_id == design_id).first():
        raise HTTPException(status_code=409, detail=f"design_id '{design_id}' already exists")
    d = Design(
        design_id=design_id,
        airfoil=payload.airfoil,
        Z_up=payload.Z_up,
        Z_xxup=payload.Z_xxup,
        Z_lo=payload.Z_lo,
        Z_xxlo=payload.Z_xxlo,
        SMA_x_position=payload.SMA_x_position,
        SMA_y_position=payload.SMA_y_position,
        SMA_activation=payload.SMA_activation,
        SMA_displacement=payload.SMA_displacement,
        morphing_angle=payload.morphing_angle,
        AoA=payload.AoA,
        velocity=payload.velocity,
        Re=payload.Re,
        Mach=payload.Mach,
        air_density=payload.air_density,
        source=payload.source,
        validation_level=0 if payload.source == "SYNTHETIC" else None,
        notes=payload.notes,
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    return _serialize(d)


@router.get("")
def list_designs(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(Design).order_by(Design.created_at.desc())
    total = q.count()
    items = q.offset(skip).limit(limit).all()
    return {"items": [_serialize(d) for d in items], "total": total, "skip": skip, "limit": limit}


@router.get("/{design_id}")
def get_design(design_id: str, db: Session = Depends(get_db)) -> dict:
    d = db.query(Design).filter(Design.design_id == design_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Design not found")
    return _serialize(d)


@router.put("/{design_id}")
def update_design(design_id: str, payload: DesignUpdate, db: Session = Depends(get_db)) -> dict:
    d = db.query(Design).filter(Design.design_id == design_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Design not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(d, key, value)
    db.commit()
    db.refresh(d)
    return _serialize(d)


@router.delete("/{design_id}", status_code=204, response_model=None)
def delete_design(design_id: str, db: Session = Depends(get_db)):
    d = db.query(Design).filter(Design.design_id == design_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Design not found")
    db.delete(d)
    db.commit()
