"""Dataset routes: synthetic generation, CSV/JSON import, listing, preview."""

from __future__ import annotations

import uuid
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.ml import datasets as ds
from app.ml import synthetic
from app.ml.spec import FEATURE_NAMES, TARGET_NAMES
from app.models import Dataset
from app.schemas import DatasetImportRequest, SyntheticDatasetRequest

router = APIRouter(prefix="/api/v1/datasets", tags=["datasets"])


def _serialize(d: Dataset) -> dict:
    return {
        "id": d.id,
        "name": d.name,
        "version": d.version,
        "format": d.format,
        "n_rows": d.n_rows,
        "source_breakdown": d.source_breakdown,
        "manifest": d.manifest,
        "created_at": d.created_at.isoformat() if d.created_at else None,
    }


def _persist(df: pd.DataFrame, name: str, version: str, manifest: dict, db: Session) -> Dataset:
    settings = get_settings()
    safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in name)
    path = settings.data_dir / "processed" / f"{safe}_{version}.csv"
    ds.save_dataset(df, path, "csv")
    ds.write_manifest(path, manifest)
    row = Dataset(
        name=name,
        version=version,
        path=str(path),
        format="csv",
        n_rows=int(len(df)),
        source_breakdown=df["source"].value_counts().to_dict() if "source" in df.columns else {},
        manifest=manifest,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.post("", status_code=201)
def create_synthetic(payload: SyntheticDatasetRequest, db: Session = Depends(get_db)) -> dict:
    df = synthetic.generate(n_samples=payload.n_samples, seed=payload.seed)
    df["group"] = np.arange(len(df)) // 10  # sweep groups for leakage-safe splitting
    manifest = synthetic.manifest(payload.n_samples, payload.seed)
    return _serialize(_persist(df, payload.name, "v1", manifest, db))


@router.post("/import", status_code=201)
def import_dataset(payload: DatasetImportRequest, db: Session = Depends(get_db)) -> dict:
    if not payload.rows:
        raise HTTPException(status_code=422, detail="no rows supplied")
    df = pd.DataFrame(payload.rows)
    if "source" not in df.columns:
        df["source"] = payload.source
    errors = ds.validate_dataframe(df, require_targets=True)
    if errors:
        raise HTTPException(status_code=422, detail={"errors": errors})
    df["group"] = np.arange(len(df)) // 10
    manifest = {
        "name": payload.name,
        "source": payload.source,
        "n_samples": int(len(df)),
        "features": FEATURE_NAMES,
        "targets": TARGET_NAMES,
        "imported": True,
    }
    return _serialize(_persist(df, payload.name, "v1", manifest, db))


@router.get("")
def list_datasets(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(Dataset).order_by(Dataset.created_at.desc())
    return {"items": [_serialize(d) for d in q.offset(skip).limit(limit).all()], "total": q.count()}


@router.get("/{dataset_id}")
def get_dataset(dataset_id: str, preview: int = Query(10, ge=0, le=100), db: Session = Depends(get_db)) -> dict:
    row = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Dataset not found")
    out = _serialize(row)
    path = Path(row.path)
    if path.exists() and preview:
        out["preview"] = pd.read_csv(path).head(preview).to_dict(orient="records")
    return out


@router.delete("/{dataset_id}", status_code=204, response_model=None)
def delete_dataset(dataset_id: str, db: Session = Depends(get_db)):
    row = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Dataset not found")
    db.delete(row)
    db.commit()
