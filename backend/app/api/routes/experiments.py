"""Research experiment endpoints."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/experiments", tags=["experiments"])


@router.get("")
def list_experiments():
    """List research experiments."""
    return {"items": [], "total": 0}


@router.post("")
def create_experiment(experiment: dict):
    """Create an experiment."""
    return {"experiment_id": "exp_1", "created": True}


@router.get("/{experiment_id}")
def get_experiment(experiment_id: str):
    """Get experiment details."""
    return {"experiment_id": experiment_id, "status": "completed"}
