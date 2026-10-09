from fastapi import APIRouter, Depends
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app import __version__
from app.config import Settings, get_settings
from app.db import get_db
from app.simulation.external import (
    AnsysFluentAdapter,
    AnsysMechanicalAdapter,
    SU2Adapter,
    XFOILAdapter,
)
from app.simulation.synthetic import SyntheticSimulationAdapter

router = APIRouter(tags=["health"])

_ADAPTERS = [
    SyntheticSimulationAdapter(),
    XFOILAdapter(),
    SU2Adapter(),
    AnsysFluentAdapter(),
    AnsysMechanicalAdapter(),
]


def _db_status(db: Session) -> str:
    try:
        db.execute(text("SELECT 1"))
        return "ok"
    except Exception as exc:  # pragma: no cover - depends on running DB
        return f"unavailable: {exc.__class__.__name__}"


def _health_payload(db: Session, settings: Settings) -> dict:
    db_status = _db_status(db)
    adapters = {a.name: ("CONNECTED" if a.is_available() else "NOT CONNECTED") for a in _ADAPTERS}
    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "service": settings.app_name,
        "version": __version__,
        "environment": settings.environment,
        "database": db_status,
        "integrations": {
            "ansys_bridge": "CONNECTED" if settings.ansys_bridge_enabled else "NOT CONNECTED",
            "pyansys": "CONNECTED" if settings.pyansys_available else "NOT CONNECTED",
            "xfoil": adapters["XFOIL"],
            "su2": adapters["SU2"],
            "ansys_fluent": adapters["ANSYS_FLUENT"],
            "ansys_mechanical": adapters["ANSYS_MECHANICAL"],
            "mlflow": "NOT CONNECTED",
        },
    }


@router.get("/api/health")
def health(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict:
    return _health_payload(db, settings)


@router.get("/api/v1/health")
def health_v1(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict:
    return _health_payload(db, settings)


@router.get("/api/v1/health/ready")
def health_ready(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict:
    """Readiness probe: only 'ready' when the database answers."""
    payload = _health_payload(db, settings)
    ready = payload["database"] == "ok"
    return {"ready": ready, "status": "ready" if ready else "not_ready", **payload}


@router.get("/api/v1/system/info")
def system_info(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict:
    from app import __version__
    from app.ml.spec import FEATURE_NAMES, TARGET_NAMES, feature_schema, target_schema

    return {
        "service": settings.app_name,
        "version": __version__,
        "environment": settings.environment,
        "features": FEATURE_NAMES,
        "targets": TARGET_NAMES,
        "feature_schema": feature_schema(),
        "target_schema": target_schema(),
        "integrations": _health_payload(db, settings)["integrations"],
    }


@router.get("/api/v1/system/status")
def system_status(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict:
    from app.models import Dataset, Design, Experiment, MLModel, SimulationResult

    def _count(model) -> int:
        try:
            return int(db.query(func.count()).select_from(model).scalar() or 0)
        except Exception:
            return 0

    return {
        **_health_payload(db, settings),
        "counts": {
            "designs": _count(Design),
            "datasets": _count(Dataset),
            "models": _count(MLModel),
            "simulations": _count(SimulationResult),
            "experiments": _count(Experiment),
        },
        "runtime": {
            "artifacts_dir": str(settings.artifacts_dir),
            "data_dir": str(settings.data_dir),
            "exchange_dir": str(settings.exchange_dir),
        },
    }
