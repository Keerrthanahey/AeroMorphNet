"""Pydantic request/response models for the AeroMorphNet API.

Bounds here are the single HTTP-facing contract; the scientific modules enforce
the same physical ranges independently.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

SourceLiteral = Literal[
    "SYNTHETIC",
    "XFOIL",
    "SU2",
    "ANSYS_FLUENT",
    "ANSYS_MECHANICAL",
    "EXPERIMENTAL",
    "SURROGATE",
    "REFERENCE_PAPER",
]


# --------------------------------------------------------------------------- #
# Designs
# --------------------------------------------------------------------------- #
class DesignCreate(BaseModel):
    design_id: str | None = None
    airfoil: str = "CUSTOM_PARSEC"
    Z_up: float = Field(0.07912, ge=0.0, le=0.20)
    Z_xxup: float = Field(-0.6448, ge=-2.0, le=0.0)
    Z_lo: float = Field(-0.03379, ge=-0.20, le=0.0)
    Z_xxlo: float = Field(0.6748, ge=0.0, le=2.0)
    SMA_x_position: float = Field(0.5, ge=0.0, le=1.0)
    SMA_y_position: float = Field(0.0, ge=0.0, le=1.0)
    SMA_activation: float = Field(0.0, ge=0.0, le=1.0)
    SMA_displacement: float = Field(0.0, ge=0.0, le=0.05)
    morphing_angle: float = Field(0.0, ge=-12.0, le=12.0)
    AoA: float = Field(5.0, ge=-12.0, le=22.0)
    velocity: float | None = Field(30.0, gt=0.0, le=340.0)
    Re: float = Field(1_000_000.0, gt=0.0, le=2.0e7)
    Mach: float = Field(0.0, ge=0.0, le=0.75)
    air_density: float | None = Field(1.225, gt=0.0)
    source: SourceLiteral = "SYNTHETIC"
    notes: str | None = None


class DesignUpdate(BaseModel):
    Z_up: float | None = Field(None, ge=0.0, le=0.20)
    Z_xxup: float | None = Field(None, ge=-2.0, le=0.0)
    Z_lo: float | None = Field(None, ge=-0.20, le=0.0)
    Z_xxlo: float | None = Field(None, ge=0.0, le=2.0)
    SMA_activation: float | None = Field(None, ge=0.0, le=1.0)
    SMA_displacement: float | None = Field(None, ge=0.0, le=0.05)
    morphing_angle: float | None = Field(None, ge=-12.0, le=12.0)
    AoA: float | None = Field(None, ge=-12.0, le=22.0)
    notes: str | None = None


# --------------------------------------------------------------------------- #
# Airfoils
# --------------------------------------------------------------------------- #
class AirfoilGenerateRequest(BaseModel):
    family: Literal["NACA2411", "NACA0012", "PARSEC"] = "PARSEC"
    Z_up: float = Field(0.07912, ge=0.0, le=0.20)
    Z_xxup: float = Field(-0.6448, ge=-2.0, le=0.0)
    Z_lo: float = Field(-0.03379, ge=-0.20, le=0.0)
    Z_xxlo: float = Field(0.6748, ge=0.0, le=2.0)
    n_points: int = Field(160, ge=20, le=1000)


class AirfoilValidateRequest(BaseModel):
    upper: list[tuple[float, float]]
    lower: list[tuple[float, float]]


class AirfoilSaveRequest(BaseModel):
    name: str
    family: Literal["NACA2411", "NACA0012", "PARSEC"] = "PARSEC"
    Z_up: float = Field(0.07912, ge=0.0, le=0.20)
    Z_xxup: float = Field(-0.6448, ge=-2.0, le=0.0)
    Z_lo: float = Field(-0.03379, ge=-0.20, le=0.0)
    Z_xxlo: float = Field(0.6748, ge=0.0, le=2.0)
    notes: str | None = None


# --------------------------------------------------------------------------- #
# SMA
# --------------------------------------------------------------------------- #
class SMAEstimateRequest(BaseModel):
    number_of_actuators: int = Field(1, ge=1, le=32)
    SMA_activation: float = Field(0.0, ge=0.0, le=1.0)
    SMA_displacement: float = Field(0.0, ge=0.0, le=0.05)
    activation_temperature_C: float = Field(50.0, ge=-40.0, le=200.0)
    applied_strain: float = Field(0.02, ge=0.0, le=0.06)
    material: str = "Nitinol"


class SMAConfigCreate(BaseModel):
    label: str | None = None
    number_of_actuators: int = Field(1, ge=1, le=32)
    SMA_x_position: float = Field(0.5, ge=0.0, le=1.0)
    SMA_y_position: float = Field(0.0, ge=0.0, le=1.0)
    orientation_deg: float = Field(0.0, ge=-90.0, le=90.0)
    SMA_activation: float = Field(0.0, ge=0.0, le=1.0)
    SMA_displacement: float = Field(0.0, ge=0.0, le=0.05)
    activation_temperature_C: float = Field(50.0, ge=-40.0, le=200.0)
    applied_strain: float = Field(0.02, ge=0.0, le=0.06)
    material: str = "Nitinol"
    notes: str | None = None


# --------------------------------------------------------------------------- #
# Predictions
# --------------------------------------------------------------------------- #
class PredictionRequest(BaseModel):
    features: dict[str, float]
    model_id: str | None = None


# --------------------------------------------------------------------------- #
# Optimization
# --------------------------------------------------------------------------- #
class OptimizationRequest(BaseModel):
    variables: list[str] = Field(default_factory=lambda: ["Z_up", "Z_xxup", "Z_lo", "Z_xxlo"])
    bounds: dict[str, tuple[float, float]] | None = None
    objective: Literal["max_LD", "min_CD", "min_energy", "weighted"] = "max_LD"
    flight_conditions: dict[str, float] = Field(
        default_factory=lambda: {"AoA_deg": 5.0, "Re": 1_000_000.0, "Mach": 0.1}
    )
    n_particles: int = Field(20, ge=2, le=100)
    n_iterations: int = Field(40, ge=1, le=500)
    seed: int = 42
    model_id: str | None = None
    stress_limit_MPa: float | None = Field(None, gt=0.0)


# --------------------------------------------------------------------------- #
# Simulations
# --------------------------------------------------------------------------- #
class SimulationRequest(BaseModel):
    design_id: str
    design: DesignCreate | None = None
    solver: Literal["SYNTHETIC", "XFOIL", "SU2", "ANSYS_FLUENT", "ANSYS_MECHANICAL"] = "SYNTHETIC"


# --------------------------------------------------------------------------- #
# Datasets
# --------------------------------------------------------------------------- #
class SyntheticDatasetRequest(BaseModel):
    name: str = "synthetic-demo"
    n_samples: int = Field(600, ge=50, le=20000)
    seed: int = 42


class DatasetImportRequest(BaseModel):
    name: str
    source: SourceLiteral = "EXPERIMENTAL"
    rows: list[dict[str, Any]]


# --------------------------------------------------------------------------- #
# Models
# --------------------------------------------------------------------------- #
class TrainRequest(BaseModel):
    dataset_id: str
    family: Literal["aeromorphnet", "random_forest", "gradient_boosting", "mlp", "gaussian_process"] = "aeromorphnet"
    name: str | None = None
    version: str = "v1"
    epochs: int = Field(200, ge=1, le=5000)
    seed: int = 42


# --------------------------------------------------------------------------- #
# Experiments
# --------------------------------------------------------------------------- #
class ExperimentCreate(BaseModel):
    name: str
    description: str | None = None
    design_id: str | None = None
    dataset_id: str | None = None
    model_id: str | None = None
    optimization_run_id: str | None = None
    simulation_id: str | None = None
    config: dict[str, Any] | None = None
    notes: str | None = None
    source: SourceLiteral = "SURROGATE"


# --------------------------------------------------------------------------- #
# ANSYS / exchange
# --------------------------------------------------------------------------- #
class AnsysExchangeRequest(BaseModel):
    design_id: str
    design: dict[str, Any]


class AnsysImportRequest(BaseModel):
    result: dict[str, Any]
