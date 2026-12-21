"""PSO optimization routes, evaluated against the registered surrogate."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.ml.spec import bounds_dict
from app.models import OptimizationRun
from app.optimization.objectives import make_surrogate_objective, stress_constraint
from app.optimization.pso import run_pso
from app.schemas import OptimizationRequest
from app.services.registry import NoModelAvailable, load_predictor

router = APIRouter(prefix="/api/v1/optimization", tags=["optimization"])


def _serialize(r: OptimizationRun) -> dict:
    return {
        "id": r.id,
        "run_id": r.run_id,
        "method": r.method,
        "objective": r.objective,
        "status": r.status,
        "population_size": r.population_size,
        "n_evaluations": r.n_evaluations,
        "best_design_id": r.best_design_id,
        "best_fitness": r.best_fitness,
        "convergence": r.convergence,
        "result": r.result,
        "error": r.error,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


@router.post("/runs", status_code=201)
def create_run(payload: OptimizationRequest, db: Session = Depends(get_db)) -> dict:
    try:
        model, model_row = load_predictor(db, payload.model_id)
    except NoModelAvailable as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    spec_bounds = bounds_dict()
    bounds = []
    for var in payload.variables:
        if var not in spec_bounds:
            raise HTTPException(status_code=422, detail=f"unknown design variable '{var}'")
        lo, hi = (payload.bounds or {}).get(var, spec_bounds[var])
        if lo >= hi:
            raise HTTPException(status_code=422, detail=f"invalid bounds for '{var}': [{lo}, {hi}]")
        bounds.append((float(lo), float(hi)))

    base = {
        "AoA_deg": 5.0,
        "Re": 1.0e6,
        "Mach": 0.1,
        "Z_up": 0.079,
        "Z_xxup": -0.64,
        "Z_lo": -0.034,
        "Z_xxlo": 0.67,
        "SMA_activation": 0.0,
        "SMA_displacement": 0.0,
        "morphing_angle_deg": 0.0,
    }
    base.update({k: float(v) for k, v in payload.flight_conditions.items()})

    objective = make_surrogate_objective(
        predict=model.predict_features,
        base_features=base,
        variables=payload.variables,
        objective=payload.objective,
    )
    constraints = []
    if payload.stress_limit_MPa:
        constraints.append(
            stress_constraint(model.predict_features, base, payload.variables, payload.stress_limit_MPa)
        )

    result = run_pso(
        objective,
        bounds,
        n_particles=payload.n_particles,
        n_iterations=payload.n_iterations,
        seed=payload.seed,
        constraints=constraints,
    )

    best = {var: float(result.best_position[i]) for i, var in enumerate(payload.variables)}
    run_id = f"opt_{uuid.uuid4().hex[:12]}"
    row = OptimizationRun(
        run_id=run_id,
        method="PSO",
        objective=payload.objective,
        status="completed",
        population_size=payload.n_particles,
        n_evaluations=result.n_evaluations,
        flight_condition=base,
        best_fitness=result.best_score,
        convergence={"best_history": result.history, "iterations": len(result.history) - 1},
        result={
            "best_variables": best,
            "model": {"id": model_row.id, "name": model_row.name, "version": model_row.version},
            "bounds": {v: list(b) for v, b in zip(payload.variables, bounds)},
            "constraints": {"stress_limit_MPa": payload.stress_limit_MPa},
        },
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return {
        **_serialize(row),
        "best_variables": best,
        "model": {"id": model_row.id, "name": model_row.name, "version": model_row.version},
        "data_provenance": (model_row.metrics or {}).get("dataset_provenance"),
        "caveat": (
            "Model-based candidate. A completed PSO run is not proof of a globally "
            "optimal or experimentally validated design; validate with a higher-fidelity solver."
        ),
    }


@router.get("/runs")
def list_runs(skip: int = 0, limit: int = Query(50, ge=1, le=500), db: Session = Depends(get_db)) -> dict:
    q = db.query(OptimizationRun).order_by(OptimizationRun.created_at.desc())
    return {"items": [_serialize(r) for r in q.offset(skip).limit(limit).all()], "total": q.count()}


@router.post("/jobs", status_code=201)
def create_job(payload: OptimizationRequest, db: Session = Depends(get_db)) -> dict:
    """Spec-canonical optimization job endpoint (same engine as POST /runs)."""
    return create_run(payload, db)


@router.get("/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)) -> dict:
    r = db.query(OptimizationRun).filter(OptimizationRun.run_id == job_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Optimization job not found")
    return _serialize(r)


@router.get("/jobs/{job_id}/results")
def get_job_results(job_id: str, db: Session = Depends(get_db)) -> dict:
    r = db.query(OptimizationRun).filter(OptimizationRun.run_id == job_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Optimization job not found")
    return {
        "job_id": r.run_id,
        "status": r.status,
        "objective": r.objective,
        "best_fitness": r.best_fitness,
        "best_variables": (r.result or {}).get("best_variables"),
        "bounds": (r.result or {}).get("bounds"),
        "convergence": r.convergence,
        "result": r.result,
    }


@router.get("/runs/{run_id}")
def get_run(run_id: str, db: Session = Depends(get_db)) -> dict:
    r = db.query(OptimizationRun).filter(OptimizationRun.run_id == run_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Optimization run not found")
    return _serialize(r)
