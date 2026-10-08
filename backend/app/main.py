from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.api import health, schemas
from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description=(
        "AeroMorphNet: AI-Driven Aerodynamic and SMA Morphing Optimization Network. "
        "Surrogate-assisted ANSYS optimisation loop with active learning."
    ),
    contact={"name": "AeroMorphNet Research Team"},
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
