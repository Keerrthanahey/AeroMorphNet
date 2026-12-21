from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.api import health, schemas
from app.api.routes import (
    airfoils,
    ansys,
    datasets,
    designs,
    experiments,
    ml_sma,
    models,
    optimization,
    predictions,
    simulations,
    sma,
    training,
)
from app.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables for local development. In Docker/PostgreSQL run
    # `alembic upgrade head` instead; create_all is idempotent and safe here.
    from app.db import Base, engine
    import app.models  # noqa: F401 - register mappers

    Base.metadata.create_all(bind=engine)
    # Ensure exchange directories exist.
    settings.exchange_incoming.mkdir(parents=True, exist_ok=True)
    settings.exchange_outgoing.mkdir(parents=True, exist_ok=True)
    settings.artifacts_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description=(
        "AeroMorphNet: AI-Driven Aerodynamic and SMA Morphing Optimization Network. "
        "Surrogate-assisted ANSYS optimisation loop with active learning."
    ),
    contact={"name": "AeroMorphNet Research Team"},
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(schemas.router)
app.include_router(designs.router)
app.include_router(airfoils.router)
app.include_router(sma.router)
app.include_router(predictions.router)
app.include_router(optimization.router)
app.include_router(simulations.router)
app.include_router(datasets.router)
app.include_router(models.router)
app.include_router(training.router)
app.include_router(experiments.router)
app.include_router(ansys.router)
app.include_router(ml_sma.router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "Internal server error", "path": str(request.url.path)})


@app.get("/api/meta", tags=["health"])
def meta() -> dict:
    return {
        "name": "AeroMorphNet",
        "tagline": "Intelligence for Adaptive Wings.",
        "version": __version__,
        "validation_levels": {
            "0": "Analytical",
            "1": "Reduced-order",
            "2": "XFOIL",
            "3": "SU2",
            "4": "ANSYS CFD",
            "5": "ANSYS CFD + FEA",
            "6": "Experimental",
        },
        "data_sources": [
            "SYNTHETIC",
            "XFOIL",
            "SU2",
            "ANSYS_FLUENT",
            "ANSYS_MECHANICAL",
            "EXPERIMENTAL",
            "SURROGATE",
            "REFERENCE_PAPER",
        ],
    }
