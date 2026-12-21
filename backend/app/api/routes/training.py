"""Training-job routes (spec-canonical /api/v1/training/jobs).

These wrap the same real training pipeline used by ``POST /api/v1/models/train``;
no logic is duplicated.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.routes.models import train as _run_training
from app.db import get_db
from app.models import TrainingRun
from app.schemas import TrainRequest

router = APIRouter(prefix="/api/v1/training", tags=["training"])


@router.post("/jobs", status_code=201)
def create_training_job(payload: TrainRequest, db: Session = Depends(get_db)) -> dict:
    result = _run_training(payload, db)
    training = result.get("training", {})
    return {
        "job_id": result["model"]["id"],
        "status": "completed",
        "model": result["model"],
        "training": training,
    }


@router.get("/jobs/{job_id}")
def get_training_job(job_id: str, db: Session = Depends(get_db)) -> dict:
    run = (
        db.query(TrainingRun)
        .filter((TrainingRun.run_id == job_id) | (TrainingRun.id == job_id))
        .first()
    )
    if not run:
        raise HTTPException(status_code=404, detail="Training job not found")
    return {
        "job_id": run.run_id,
        "id": run.id,
        "dataset_id": run.dataset_id,
        "model_family": run.model_family,
        "status": run.status,
        "metrics": run.metrics,
        "error": run.error,
        "created_at": run.created_at.isoformat() if run.created_at else None,
    }
