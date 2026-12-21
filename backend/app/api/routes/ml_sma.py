"""SMA + ML + PSO endpoints for AeroMorphNet."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

from app.services.ml_sma_service import MLSMAService

router = APIRouter(prefix="/api/ml", tags=["ml-sma"])
svc = MLSMAService()


@router.get("/health")
def ml_health():
    return {"status": "ok", "service": "ml-sma"}


@router.post("/dataset/generate")
def dataset_generate(payload: dict[str, Any]):
    n = payload.get("number_of_samples", payload.get("n_samples", 1500))
    seed = payload.get("random_seed", payload.get("seed", 42))
    modes = payload.get("flight_modes") or ["take_off", "cruise", "landing"]
    try:
        return svc.generate_dataset(n_samples=n, seed=seed, flight_modes=modes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dataset/stats")
def dataset_stats():
    return svc.dataset_stats()


@router.post("/train")
def train(payload: dict[str, Any] | None = None):
    payload = payload or {}
    seed = payload.get("seed", 42)
    try:
        return svc.train(seed=seed)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
def status():
    return svc.status()


@router.get("/models")
def models():
    return svc.models_list()


@router.get("/metrics")
def metrics():
    if svc.metrics_path.exists():
        import json
        return json.loads(svc.metrics_path.read_text())
    raise HTTPException(status_code=404, detail="Metrics not available. Train models first.")


@router.post("/predict")
def predict(payload: dict[str, Any]):
    try:
        return svc.predict(payload)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/optimize")
def optimize(payload: dict[str, Any]):
    try:
        return svc.optimize(payload)
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
