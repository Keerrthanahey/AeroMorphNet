"""Training job endpoints."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/training", tags=["training"])


@router.post("/jobs")
def create_training_job(job: dict):
    """Create a training job."""
    return {"job_id": "job_1", "status": "queued"}


@router.get("/jobs/{job_id}")
def get_training_job(job_id: str):
    """Get training job status."""
    return {"job_id": job_id, "status": "completed", "model_id": "model_1"}
