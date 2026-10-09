"""Model registry helpers: resolve a registered model to a loadable predictor."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy.orm import Session

from app.ml.inference import LoadedModel, load_artifact
from app.models import MLModel


class NoModelAvailable(RuntimeError):
    pass


def latest_registered(db: Session) -> MLModel | None:
    return (
        db.query(MLModel)
        .filter(MLModel.is_registered.is_(True))
        .order_by(MLModel.created_at.desc())
        .first()
    )


def resolve(db: Session, model_id: str | None = None) -> MLModel:
    if model_id:
        row = db.query(MLModel).filter((MLModel.id == model_id) | (MLModel.name == model_id)).first()
    else:
        row = latest_registered(db)
    if row is None:
        raise NoModelAvailable(
            "No trained model is registered. Train a model via POST /api/v1/models/train first."
        )
    return row


def load_predictor(db: Session, model_id: str | None = None) -> tuple[LoadedModel, MLModel]:
    row = resolve(db, model_id)
    if not row.artifact_path or not Path(row.artifact_path).exists():
        raise NoModelAvailable(f"artifact for model '{row.name}' v{row.version} is missing on disk")
    return load_artifact(row.artifact_path), row
