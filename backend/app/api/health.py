from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import __version__
from app.config import Settings, get_settings
from app.db import get_db

router = APIRouter(tags=["health"])


@router.get("/api/health")
def health(db: Session = Depends(get_db), settings: Settings = Depends(get_settings)) -> dict:
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:  # pragma: no cover - depends on running Postgres
        db_status = f"unavailable: {exc.__class__.__name__}"

    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "service": settings.app_name,
        "version": __version__,
        "environment": settings.environment,
        "database": db_status,
        "integrations": {
            "ansys_bridge": "CONNECTED" if settings.ansys_bridge_enabled else "NOT CONNECTED",
            "pyansys": "CONNECTED" if settings.pyansys_available else "NOT CONNECTED",
            "xfoil": "CONNECTED" if settings.xfoil_available else "NOT CONNECTED",
            "su2": "CONNECTED" if settings.su2_available else "NOT CONNECTED",
            "mlflow": "NOT CONNECTED",
        },
    }
