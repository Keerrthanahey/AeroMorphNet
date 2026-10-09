"""Inference routes backed by the registered model registry."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Prediction
from app.schemas import PredictionRequest
from app.services.registry import NoModelAvailable, load_predictor

router = APIRouter(prefix="/api/v1/predictions", tags=["predictions"])


@router.post("", status_code=201)
def create_prediction(payload: PredictionRequest, db: Session = Depends(get_db)) -> dict:
    try:
        model, row = load_predictor(db, payload.model_id)
    except NoModelAvailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    try:
        output = model.predict_features(payload.features)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    warnings = [
        "Surrogate prediction from a model trained on the registered dataset.",
        "Model-based estimate, not a validated CFD/FEA or experimental result.",
    ]
    p = Prediction(
        design_id=payload.features.get("design_id") if isinstance(payload.features.get("design_id"), str) else None,
        model_id=row.id,
        model_version=row.version,
        source="SURROGATE",
        features={k: float(v) for k, v in payload.features.items() if isinstance(v, (int, float))},
        predictions=output["predictions"],
        uncertainty=output.get("prediction_std"),
        warnings=warnings,
    )
    db.add(p)
    db.commit()
    db.refresh(p)

    return {
        "prediction_id": p.id,
        "model": {"id": row.id, "name": row.name, "version": row.version, "family": row.family},
        "predictions": output["predictions"],
        "prediction_std": output.get("prediction_std"),
        "units": output.get("units", {}),
        "source": "SURROGATE",
        "dataset_provenance": (row.metrics or {}).get("dataset_provenance") if isinstance(row.metrics, dict) else None,
        "warnings": warnings,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    }


@router.get("")
def list_predictions(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(Prediction).order_by(Prediction.created_at.desc())
    items = [
        {
            "prediction_id": p.id,
            "model_id": p.model_id,
            "model_version": p.model_version,
            "predictions": p.predictions,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        }
        for p in q.offset(skip).limit(limit).all()
    ]
    return {"items": items, "total": q.count()}


@router.get("/{prediction_id}")
def get_prediction(prediction_id: str, db: Session = Depends(get_db)) -> dict:
    p = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return {
        "prediction_id": p.id,
        "model_id": p.model_id,
        "model_version": p.model_version,
        "features": p.features,
        "predictions": p.predictions,
        "uncertainty": p.uncertainty,
        "source": p.source,
        "warnings": p.warnings,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    }
