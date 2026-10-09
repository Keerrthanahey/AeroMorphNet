import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def _uuid() -> str:
    return uuid.uuid4().hex


def _now() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now, nullable=False
    )


class ProvenanceMixin:
    """Research reproducibility: every persisted scientific row carries its provenance."""

    source: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    model_version: Mapped[str | None] = mapped_column(String(64))
    simulation_version: Mapped[str | None] = mapped_column(String(64))
    geometry_version: Mapped[str | None] = mapped_column(String(64))
    ansys_version: Mapped[str | None] = mapped_column(String(64))
    solver: Mapped[str | None] = mapped_column(String(64))
    converged: Mapped[bool | None] = mapped_column(Boolean)
    validation_level: Mapped[int | None] = mapped_column(Integer)
    provenance: Mapped[dict | None] = mapped_column(JSON)


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    display_name: Mapped[str | None] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(32), default="researcher")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class AirfoilConfiguration(TimestampMixin, Base):
    __tablename__ = "airfoil_configurations"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    family: Mapped[str] = mapped_column(String(32), default="CUSTOM_PARSEC")
    Z_up: Mapped[float] = mapped_column(Float, nullable=False)
    Z_xxup: Mapped[float] = mapped_column(Float, nullable=False)
    Z_lo: Mapped[float] = mapped_column(Float, nullable=False)
    Z_xxlo: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class SMAConfiguration(TimestampMixin, Base):
    __tablename__ = "sma_configurations"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    label: Mapped[str | None] = mapped_column(String(120))
    number_of_actuators: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    SMA_x_position: Mapped[float] = mapped_column(Float, nullable=False)
    SMA_y_position: Mapped[float] = mapped_column(Float, nullable=False)
    SMA_activation: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    SMA_displacement: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    material: Mapped[str | None] = mapped_column(String(64))
    notes: Mapped[str | None] = mapped_column(Text)


class Design(TimestampMixin, ProvenanceMixin, Base):
    __tablename__ = "designs"
    __table_args__ = (UniqueConstraint("design_id", name="uq_designs_design_id"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    design_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    parent_run_id: Mapped[str | None] = mapped_column(String(32), ForeignKey("optimization_runs.id"))
    airfoil: Mapped[str] = mapped_column(String(32), nullable=False, default="CUSTOM_PARSEC")

    Z_up: Mapped[float] = mapped_column(Float, nullable=False)
    Z_xxup: Mapped[float] = mapped_column(Float, nullable=False)
    Z_lo: Mapped[float] = mapped_column(Float, nullable=False)
    Z_xxlo: Mapped[float] = mapped_column(Float, nullable=False)

    SMA_x_position: Mapped[float] = mapped_column(Float, nullable=False)
    SMA_y_position: Mapped[float] = mapped_column(Float, nullable=False)
    SMA_activation: Mapped[float] = mapped_column(Float, nullable=False)
    SMA_displacement: Mapped[float] = mapped_column(Float, nullable=False)
    morphing_angle: Mapped[float] = mapped_column(Float, nullable=False)

    AoA: Mapped[float] = mapped_column(Float, nullable=False)
    velocity: Mapped[float | None] = mapped_column(Float)
    Re: Mapped[float] = mapped_column(Float, nullable=False)
    Mach: Mapped[float] = mapped_column(Float, nullable=False)
    air_density: Mapped[float | None] = mapped_column(Float, default=1.225)

    notes: Mapped[str | None] = mapped_column(Text)

    simulation_jobs = relationship("SimulationJob", back_populates="design")


class SimulationJob(TimestampMixin, Base):
    __tablename__ = "simulation_jobs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    job_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    design_pk: Mapped[str | None] = mapped_column(String(32), ForeignKey("designs.id"))
    queue: Mapped[str] = mapped_column(String(32), default="simulation_queue")
    engine: Mapped[str] = mapped_column(String(32), nullable=False, default="SYNTHETIC")
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    progress: Mapped[float] = mapped_column(Float, default=0.0)
    error: Mapped[str | None] = mapped_column(Text)
    payload: Mapped[dict | None] = mapped_column(JSON)

    design = relationship("Design", back_populates="simulation_jobs")
    results = relationship("SimulationResult", back_populates="job")


class SimulationResult(TimestampMixin, ProvenanceMixin, Base):
    __tablename__ = "simulation_results"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    design_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    job_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("simulation_jobs.job_id"))
    status: Mapped[str] = mapped_column(String(32), default="completed")
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, nullable=False)

    CL: Mapped[float | None] = mapped_column(Float)
    CD: Mapped[float | None] = mapped_column(Float)
    LD: Mapped[float | None] = mapped_column(Float)
    CM: Mapped[float | None] = mapped_column(Float)

    stress_max: Mapped[float | None] = mapped_column(Float)
    strain_max: Mapped[float | None] = mapped_column(Float)
    deformation_max: Mapped[float | None] = mapped_column(Float)
    factor_of_safety: Mapped[float | None] = mapped_column(Float)

    SMA_force: Mapped[float | None] = mapped_column(Float)
    SMA_displacement: Mapped[float | None] = mapped_column(Float)
    energy: Mapped[float | None] = mapped_column(Float)
    temperature: Mapped[float | None] = mapped_column(Float)
    uncertainty: Mapped[float | None] = mapped_column(Float)

    simulation_time: Mapped[float | None] = mapped_column(Float)
    mesh_info: Mapped[dict | None] = mapped_column(JSON)
    residuals: Mapped[dict | None] = mapped_column(JSON)
    error: Mapped[str | None] = mapped_column(Text)

    job = relationship("SimulationJob", back_populates="results")


class OptimizationRun(TimestampMixin, Base):
    __tablename__ = "optimization_runs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    run_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    method: Mapped[str] = mapped_column(String(32), nullable=False)
    objective: Mapped[str] = mapped_column(String(32), default="max_LD")
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    population_size: Mapped[int | None] = mapped_column(Integer)
    n_evaluations: Mapped[int | None] = mapped_column(Integer, default=0)
    flight_condition: Mapped[dict | None] = mapped_column(JSON)
    best_design_id: Mapped[str | None] = mapped_column(String(128))
    best_fitness: Mapped[float | None] = mapped_column(Float)
    convergence: Mapped[dict | None] = mapped_column(JSON)
    result: Mapped[dict | None] = mapped_column(JSON)
    error: Mapped[str | None] = mapped_column(Text)


class MLModel(TimestampMixin, Base):
    __tablename__ = "ml_models"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(64), nullable=False)
    family: Mapped[str] = mapped_column(String(64), nullable=False)
    artifact_path: Mapped[str | None] = mapped_column(String(512))
    metrics: Mapped[dict | None] = mapped_column(JSON)
    is_registered: Mapped[bool] = mapped_column(Boolean, default=False)

    __table_args__ = (UniqueConstraint("name", "version", name="uq_ml_model_name_version"),)


class Dataset(TimestampMixin, Base):
    __tablename__ = "datasets"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(64), nullable=False, default="v1")
    path: Mapped[str] = mapped_column(String(512), nullable=False)
    format: Mapped[str] = mapped_column(String(16), default="parquet")
    n_rows: Mapped[int | None] = mapped_column(Integer)
    source_breakdown: Mapped[dict | None] = mapped_column(JSON)
    manifest: Mapped[dict | None] = mapped_column(JSON)


class TrainingRun(TimestampMixin, Base):
    __tablename__ = "training_runs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    run_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    dataset_id: Mapped[str | None] = mapped_column(String(32), ForeignKey("datasets.id"))
    model_family: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    metrics: Mapped[dict | None] = mapped_column(JSON)
    mlflow_run_id: Mapped[str | None] = mapped_column(String(128))
    error: Mapped[str | None] = mapped_column(Text)


class AnsysRun(TimestampMixin, Base):
    __tablename__ = "ansys_runs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    design_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    adapter: Mapped[str] = mapped_column(String(32), nullable=False, default="FILE_EXCHANGE")
    mode: Mapped[str] = mapped_column(String(32), default="FILE_EXCHANGE")
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    incoming_path: Mapped[str | None] = mapped_column(String(512))
    outgoing_path: Mapped[str | None] = mapped_column(String(512))
    result: Mapped[dict | None] = mapped_column(JSON)
    error: Mapped[str | None] = mapped_column(Text)


class Prediction(TimestampMixin, Base):
    __tablename__ = "predictions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    design_id: Mapped[str | None] = mapped_column(String(128), index=True)
    model_id: Mapped[str | None] = mapped_column(String(32))
    model_version: Mapped[str | None] = mapped_column(String(64))
    source: Mapped[str] = mapped_column(String(32), default="SURROGATE", index=True)
    features: Mapped[dict | None] = mapped_column(JSON)
    predictions: Mapped[dict | None] = mapped_column(JSON)
    uncertainty: Mapped[dict | None] = mapped_column(JSON)
    warnings: Mapped[dict | None] = mapped_column(JSON)


class Experiment(TimestampMixin, Base):
    __tablename__ = "experiments"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    experiment_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), default="draft", index=True)
    design_id: Mapped[str | None] = mapped_column(String(128))
    dataset_id: Mapped[str | None] = mapped_column(String(32))
    model_id: Mapped[str | None] = mapped_column(String(32))
    optimization_run_id: Mapped[str | None] = mapped_column(String(128))
    simulation_id: Mapped[str | None] = mapped_column(String(128))
    config: Mapped[dict | None] = mapped_column(JSON)
    result: Mapped[dict | None] = mapped_column(JSON)
    notes: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(32), default="SURROGATE", index=True)


class ExperimentArtifact(TimestampMixin, Base):
    __tablename__ = "experiment_artifacts"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=_uuid)
    experiment_id: Mapped[str] = mapped_column(String(64), ForeignKey("experiments.experiment_id"), index=True)
    kind: Mapped[str] = mapped_column(String(32), default="file")
    path: Mapped[str | None] = mapped_column(String(512))
    meta: Mapped[dict | None] = mapped_column(JSON)
