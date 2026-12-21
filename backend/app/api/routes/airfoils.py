"""Airfoil geometry generation, validation and persistence routes."""

from __future__ import annotations

import numpy as np
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AirfoilConfiguration
from app.schemas import AirfoilGenerateRequest, AirfoilSaveRequest
from app.services import airfoil as naca
from app.services.parsec import parsec_geometry, parsec_properties, parsec_valid

router = APIRouter(prefix="/api/v1/airfoils", tags=["airfoils"])


def _serialize(a: AirfoilConfiguration) -> dict:
    return {
        "id": a.id,
        "name": a.name,
        "family": a.family,
        "Z_up": a.Z_up,
        "Z_xxup": a.Z_xxup,
        "Z_lo": a.Z_lo,
        "Z_xxlo": a.Z_xxlo,
        "notes": a.notes,
        "created_at": a.created_at.isoformat() if a.created_at else None,
    }


@router.post("/generate")
def generate(payload: AirfoilGenerateRequest) -> dict:
    try:
        if payload.family in ("NACA2411", "NACA0012"):
            code = "2411" if payload.family == "NACA2411" else "0012"
            geom = naca.naca_4digit(code, n_points=payload.n_points)
            props = naca.compute_airfoil_properties(geom["upper"], geom["lower"])
        else:
            geom = parsec_geometry(
                payload.Z_up, payload.Z_xxup, payload.Z_lo, payload.Z_xxlo, n_points=payload.n_points
            )
            props = parsec_properties(geom["upper"], geom["lower"])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    valid, errors = parsec_valid(geom["upper"], geom["lower"])
    return {
        "family": payload.family,
        "chord": 1.0,
        "units": {"x": "x/c", "z": "z/c"},
        "upper": geom["upper"],
        "lower": geom["lower"],
        "coefficients": geom.get("coefficients"),
        "properties": props,
        "validation": {"valid": valid, "errors": errors},
    }


@router.post("/validate")
def validate(payload: dict) -> dict:
    upper = payload.get("upper")
    lower = payload.get("lower")
    if not upper or not lower:
        raise HTTPException(status_code=422, detail="upper and lower coordinate lists are required")
    valid, errors = parsec_valid(upper, lower)
    props = {}
    try:
        props = naca.compute_airfoil_properties(upper, lower)
    except Exception:
        pass
    return {"valid": valid, "errors": errors, "properties": props}


@router.get("")
def list_airfoils(
    skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)
) -> dict:
    q = db.query(AirfoilConfiguration).order_by(AirfoilConfiguration.created_at.desc())
    return {"items": [_serialize(a) for a in q.offset(skip).limit(limit).all()], "total": q.count()}


@router.post("", status_code=201)
def save_airfoil(payload: AirfoilSaveRequest, db: Session = Depends(get_db)) -> dict:
    try:
        parsec_geometry(payload.Z_up, payload.Z_xxup, payload.Z_lo, payload.Z_xxlo)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    row = AirfoilConfiguration(
        name=payload.name,
        family=payload.family,
        Z_up=payload.Z_up,
        Z_xxup=payload.Z_xxup,
        Z_lo=payload.Z_lo,
        Z_xxlo=payload.Z_xxlo,
        notes=payload.notes,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _serialize(row)


@router.get("/{airfoil_id}")
def get_airfoil(airfoil_id: str, n_points: int = Query(160, ge=20, le=1000), db: Session = Depends(get_db)) -> dict:
    row = db.query(AirfoilConfiguration).filter(AirfoilConfiguration.id == airfoil_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Airfoil configuration not found")
    geom = parsec_geometry(row.Z_up, row.Z_xxup, row.Z_lo, row.Z_xxlo, n_points=n_points)
    valid, errors = parsec_valid(geom["upper"], geom["lower"])
    return {**_serialize(row), "upper": geom["upper"], "lower": geom["lower"], "validation": {"valid": valid, "errors": errors}}


@router.delete("/{airfoil_id}", status_code=204, response_model=None)
def delete_airfoil(airfoil_id: str, db: Session = Depends(get_db)):
    row = db.query(AirfoilConfiguration).filter(AirfoilConfiguration.id == airfoil_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Airfoil configuration not found")
    db.delete(row)
    db.commit()
