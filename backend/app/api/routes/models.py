"""Model registry and training routes."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.ml.train import train_model
from app.models import Dataset, MLModel, TrainingRun
from app.schemas import TrainRequest

router = APIRouter(prefix="/api/v1/models", tags=["models"])


def _serialize(m: MLModel) -> dict:
    return {
        "id": m.id,
        "name": m.name,
        "version": m.version,
        "family": m.family,
        "is_registered": m.is_registered,
        "metrics": m.metrics,
        "created_at": m.created_at.isoformat() if m.created_at else None,
    }


@router.post("/train", status_code=201)
def train(payload: TrainRequest, db: Session = Depends(get_db)) -> dict:
    dataset = db.query(Dataset).filter(Dataset.id == payload.dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    path = Path(dataset.path)
    if not path.exists():
        raise HTTPException(status_code=410, detail=f"Dataset file missing: {path}")

    run = TrainingRun(
        run_id=f"train_{payload.family}_{payload.version}",
        dataset_id=dataset.id,
        model_family=payload.family,
        status="running",
    )
    db.add(run)
    db.commit()

    df = pd.read_csv(path)
    name = payload.name or f"aeromorphnet-{payload.family}"
    try:
        meta = train_model(
            payload.family,
            df,
            get_settings().artifacts_dir,
            name=name,
            version=payload.version,
            seed=payload.seed,
            epochs=payload.epochs,
        )
    except Exception as exc:  # surface training failures honestly
        run.status = "failed"
        run.error = str(exc)
        db.commit()
        raise HTTPException(status_code=422, detail=f"training failed: {exc}") from exc

    meta["dataset_id"] = dataset.id
    meta["dataset_name"] = dataset.name
    meta["dataset_provenance"] = dataset.source_breakdown

    existing = (
        db.query(MLModel).filter(MLModel.name == name, MLModel.version == payload.version).first()
    )
    if existing:
        db.delete(existing)
        db.commit()

    row = MLModel(
        name=name,
        version=payload.version,
        family=payload.family,
        artifact_path=meta["artifact_path"],
        metrics=meta,
        is_registered=True,
    )
    db.add(row)
    run.status = "completed"
    run.metrics = meta
    db.commit()
    db.refresh(row)
    return {"model": _serialize(row), "training": meta}


@router.get("")
def list_models(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(MLModel).order_by(MLModel.created_at.desc())
    return {"items": [_serialize(m) for m in q.offset(skip).limit(limit).all()], "total": q.count()}


@router.get("/{model_id}")
def get_model(model_id: str, db: Session = Depends(get_db)) -> dict:
    m = db.query(MLModel).filter((MLModel.id == model_id) | (MLModel.name == model_id)).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    return _serialize(m)


@router.post("/{model_id}/evaluate")
def evaluate_model(model_id: str, db: Session = Depends(get_db)) -> dict:
    """Re-run held-out evaluation for a registered model on its dataset."""
    from app.ml.datasets import split_indices
    from app.ml.evaluate import regression_metrics
    from app.ml.inference import load_artifact
    from app.ml.train import prepare_xy

    m = db.query(MLModel).filter((MLModel.id == model_id) | (MLModel.name == model_id)).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    meta = m.metrics or {}
    if not m.artifact_path or not Path(m.artifact_path).exists():
        raise HTTPException(status_code=410, detail="model artifact missing on disk")
    ds_id = meta.get("dataset_id")
    ds = db.query(Dataset).filter(Dataset.id == ds_id).first() if ds_id else None
    if ds is None or not Path(ds.path).exists():
        return {
            "model_id": m.id,
            "evaluated": False,
            "reason": "linked dataset is unavailable; returning stored training metrics",
            "stored_metrics": meta.get("metrics"),
        }

    df = pd.read_csv(ds.path)
    targets = meta.get("targets") or []
    X, Y = prepare_xy(df, targets)
    groups = df["group"].to_numpy() if "group" in df.columns else None
    _, _, test_idx = split_indices(len(df), groups=groups, seed=int(meta.get("seed", 42)))
    model = load_artifact(m.artifact_path)
    pred, _ = model.predict_raw(X[test_idx])
    metrics = regression_metrics(Y[test_idx], pred, targets)
    return {
        "model_id": m.id,
        "name": m.name,
        "version": m.version,
        "evaluated": True,
        "n_test": int(len(test_idx)),
        "dataset_id": ds.id,
        "dataset_provenance": ds.source_breakdown,
        "metrics": metrics,
        "caveat": "Held-out evaluation on the registered dataset; synthetic data is not real-world accuracy.",
    }


@router.get("/{model_id}/metrics")
def get_metrics(model_id: str, db: Session = Depends(get_db)) -> dict:
    m = db.query(MLModel).filter((MLModel.id == model_id) | (MLModel.name == model_id)).first()
    if not m:
        raise HTTPException(status_code=404, detail="Model not found")
    return {
        "model_id": m.id,
        "name": m.name,
        "version": m.version,
        "dataset_id": (m.metrics or {}).get("dataset_id"),
        "dataset_provenance": (m.metrics or {}).get("dataset_provenance"),
        "metrics": (m.metrics or {}).get("metrics"),
        "features": (m.metrics or {}).get("features"),
        "targets": (m.metrics or {}).get("targets"),
    }
