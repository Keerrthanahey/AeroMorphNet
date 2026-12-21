"""Research experiment routes: create, list, read, export reproducible reports."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import (
    Dataset,
    Design,
    Experiment,
    MLModel,
    OptimizationRun,
    SimulationResult,
)
from app.schemas import ExperimentCreate

router = APIRouter(prefix="/api/v1/experiments", tags=["experiments"])


def _serialize(e: Experiment) -> dict:
    return {
        "id": e.id,
        "experiment_id": e.experiment_id,
        "name": e.name,
        "description": e.description,
        "status": e.status,
        "design_id": e.design_id,
        "dataset_id": e.dataset_id,
        "model_id": e.model_id,
        "optimization_run_id": e.optimization_run_id,
        "simulation_id": e.simulation_id,
        "config": e.config,
        "result": e.result,
        "source": e.source,
        "notes": e.notes,
        "created_at": e.created_at.isoformat() if e.created_at else None,
    }


@router.post("", status_code=201)
def create_experiment(payload: ExperimentCreate, db: Session = Depends(get_db)) -> dict:
    experiment_id = f"exp_{uuid.uuid4().hex[:12]}"
    snapshot: dict = {}

    if payload.design_id:
        d = db.query(Design).filter(Design.design_id == payload.design_id).first()
        if d:
            snapshot["design"] = {
                "design_id": d.design_id,
                "Z_up": d.Z_up,
                "Z_xxup": d.Z_xxup,
                "Z_lo": d.Z_lo,
                "Z_xxlo": d.Z_xxlo,
                "AoA": d.AoA,
                "Re": d.Re,
                "Mach": d.Mach,
                "source": d.source,
            }
    if payload.dataset_id:
        ds = db.query(Dataset).filter(Dataset.id == payload.dataset_id).first()
        if ds:
            snapshot["dataset"] = {"id": ds.id, "name": ds.name, "version": ds.version, "source_breakdown": ds.source_breakdown}
    if payload.model_id:
        m = db.query(MLModel).filter((MLModel.id == payload.model_id) | (MLModel.name == payload.model_id)).first()
        if m:
            snapshot["model"] = {"id": m.id, "name": m.name, "version": m.version, "family": m.family}
    if payload.optimization_run_id:
        o = db.query(OptimizationRun).filter(OptimizationRun.run_id == payload.optimization_run_id).first()
        if o:
            snapshot["optimization"] = {"run_id": o.run_id, "best_fitness": o.best_fitness, "best_design_id": o.best_design_id}
    if payload.simulation_id:
        s = db.query(SimulationResult).filter(SimulationResult.id == payload.simulation_id).first()
        if s:
            snapshot["simulation"] = {"id": s.id, "source": s.source, "CL": s.CL, "CD": s.CD, "LD": s.LD}

    e = Experiment(
        experiment_id=experiment_id,
        name=payload.name,
        description=payload.description,
        status="saved",
        design_id=payload.design_id,
        dataset_id=payload.dataset_id,
        model_id=payload.model_id,
        optimization_run_id=payload.optimization_run_id,
        simulation_id=payload.simulation_id,
        config=payload.config,
        result=snapshot,
        notes=payload.notes,
        source=payload.source,
    )
    db.add(e)
    db.commit()
    db.refresh(e)
    return _serialize(e)


@router.get("")
def list_experiments(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(Experiment).order_by(Experiment.created_at.desc())
    return {"items": [_serialize(e) for e in q.offset(skip).limit(limit).all()], "total": q.count()}


@router.get("/{experiment_id}/export")
def export_experiment(experiment_id: str, db: Session = Depends(get_db)) -> JSONResponse:
    e = db.query(Experiment).filter(Experiment.experiment_id == experiment_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Experiment not found")
    report = {
        "report_version": "1.0",
        "experiment": _serialize(e),
        "reproduce": {
            "note": "Regenerate the dataset, retrain the model and rerun PSO with the same seed.",
        },
    }
    settings = get_settings()
    out_dir = settings.artifacts_dir / "experiments"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{experiment_id}.json"
    path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    report["export_path"] = str(Path(path))
    return JSONResponse(report)


@router.get("/{experiment_id}")
def get_experiment(experiment_id: str, db: Session = Depends(get_db)) -> dict:
    e = db.query(Experiment).filter(Experiment.experiment_id == experiment_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return _serialize(e)
