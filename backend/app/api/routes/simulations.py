"""Simulation routes across synthetic and optional external adapters."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Design, SimulationJob, SimulationResult
from app.schemas import SimulationRequest
from app.simulation.external import all_adapters

router = APIRouter(prefix="/api/v1/simulations", tags=["simulations"])


def _adapter(name: str):
    for a in all_adapters():
        if a.name == name:
            return a
    raise HTTPException(status_code=422, detail=f"unknown solver '{name}'")


def _serialize(r: SimulationResult) -> dict:
    return {
        "id": r.id,
        "design_id": r.design_id,
        "job_id": r.job_id,
        "status": r.status,
        "source": r.source,
        "solver": r.solver,
        "converged": r.converged,
        "validation_level": r.validation_level,
        "CL": r.CL,
        "CD": r.CD,
        "LD": r.LD,
        "stress_max": r.stress_max,
        "deformation_max": r.deformation_max,
        "energy": r.energy,
        "uncertainty": r.uncertainty,
        "mesh_info": r.mesh_info,
        "residuals": r.residuals,
        "error": r.error,
        "provenance": r.provenance,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


@router.post("", status_code=201)
def run_simulation(payload: SimulationRequest, db: Session = Depends(get_db)) -> dict:
    adapter = _adapter(payload.solver)
    design = None
    if payload.design is not None:
        design = payload.design.model_dump()
    else:
        row = db.query(Design).filter(Design.design_id == payload.design_id).first()
        if not row:
            raise HTTPException(
                status_code=404,
                detail="Design not found. Provide 'design' or create the design first.",
            )
        design = {
            "design_id": row.design_id,
            "Z_up": row.Z_up,
            "Z_xxup": row.Z_xxup,
            "Z_lo": row.Z_lo,
            "Z_xxlo": row.Z_xxlo,
            "SMA_activation": row.SMA_activation,
            "SMA_displacement": row.SMA_displacement,
            "morphing_angle": row.morphing_angle,
            "AoA": row.AoA,
            "Re": row.Re,
            "Mach": row.Mach,
            "velocity": row.velocity,
            "air_density": row.air_density,
        }
    design["design_id"] = payload.design_id

    job_id = f"sim_{uuid.uuid4().hex[:12]}"
    job = SimulationJob(job_id=job_id, engine=adapter.name, status="running", payload=design)
    db.add(job)
    db.commit()

    result = adapter.run(design)

    if result.status != "completed":
        job.status = result.status
        job.error = "; ".join(result.errors) or result.status
        db.commit()
        return {
            "job_id": job_id,
            "status": result.status,
            "errors": result.errors,
            "capability": adapter.capabilities(),
        }

    values = result.values
    sr = SimulationResult(
        design_id=result.design_id,
        job_id=job_id,
        status=result.status,
        source=result.source,
        solver=result.solver,
        converged=result.converged,
        validation_level=result.validation_level,
        CL=values.get("CL"),
        CD=values.get("CD"),
        LD=values.get("LD"),
        stress_max=values.get("stress_max_MPa"),
        deformation_max=values.get("deformation_max_mm"),
        energy=values.get("energy_J"),
        provenance={**result.provenance, "warnings": result.warnings, "units": result.units},
        residuals=None,
    )
    db.add(sr)
    job.status = "completed"
    db.commit()
    db.refresh(sr)
    return {
        "job_id": job_id,
        "status": result.status,
        "result": _serialize(sr),
        "capability": adapter.capabilities(),
        "warnings": result.warnings,
    }


@router.get("")
def list_simulations(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(SimulationResult).order_by(SimulationResult.created_at.desc())
    return {"items": [_serialize(r) for r in q.offset(skip).limit(limit).all()], "total": q.count()}


@router.get("/adapters")
def list_adapters() -> dict:
    return {"adapters": [a.capabilities() for a in all_adapters()]}


@router.post("/jobs", status_code=201)
def create_simulation_job(payload: SimulationRequest, db: Session = Depends(get_db)) -> dict:
    """Spec-canonical simulation job endpoint (same execution path as POST '')."""
    return run_simulation(payload, db)


@router.get("/jobs/{job_id}")
def get_simulation_job(job_id: str, db: Session = Depends(get_db)) -> dict:
    job = db.query(SimulationJob).filter(SimulationJob.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Simulation job not found")
    return {
        "job_id": job.job_id,
        "engine": job.engine,
        "status": job.status,
        "error": job.error,
        "payload": job.payload,
        "created_at": job.created_at.isoformat() if job.created_at else None,
    }


@router.get("/jobs/{job_id}/results")
def get_simulation_job_results(job_id: str, db: Session = Depends(get_db)) -> dict:
    job = db.query(SimulationJob).filter(SimulationJob.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Simulation job not found")
    results = db.query(SimulationResult).filter(SimulationResult.job_id == job_id).all()
    return {"job_id": job_id, "status": job.status, "results": [_serialize(r) for r in results]}


@router.get("/{simulation_id}")
def get_simulation(simulation_id: str, db: Session = Depends(get_db)) -> dict:
    r = db.query(SimulationResult).filter(SimulationResult.id == simulation_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Simulation not found")
    return _serialize(r)
