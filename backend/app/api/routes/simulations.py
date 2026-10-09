"""Simulation endpoints."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/v1/simulations", tags=["simulations"])


@router.post("/jobs")
def create_simulation_job(job: dict):
    """Submit a simulation job."""
    return {"job_id": "sim_1", "status": "queued"}


@router.get("/jobs/{job_id}")
def get_simulation_job(job_id: str):
    """Get simulation job status."""
    return {"job_id": job_id, "status": "completed"}


@router.get("/jobs/{job_id}/results")
def get_simulation_results(job_id: str):
    """Get simulation results."""
    return {"CL": 0.8, "CD": 0.05, "results_provenance": "synthetic"}


@router.get("/adapters")
def get_available_adapters():
    """List available simulation adapters."""
    return {
        "adapters": [
            {"name": "synthetic", "available": True, "description": "Synthetic analytical results"},
            {"name": "xfoil", "available": False, "description": "XFOIL aerodynamic solver"},
            {"name": "su2", "available": False, "description": "SU2 multiphysics solver"},
        ]
    }
