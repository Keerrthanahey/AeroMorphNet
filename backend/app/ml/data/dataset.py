"""ML dataset generation and management."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def generate_synthetic_aerodynamic_dataset(n_samples: int = 500, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic aerodynamic dataset with physical relationships.

    This dataset is SYNTHETIC and intended for development and testing only.
    It uses approximate analytical relationships and does not represent
    validated experimental or CFD data.

    Args:
        n_samples: Number of samples to generate
        seed: Random seed for reproducibility

    Returns:
        DataFrame with features and targets
    """
    np.random.seed(seed)

    # Flight conditions
    AoA = np.random.uniform(-5, 15, n_samples)  # Angle of attack (degrees)
    velocity = np.random.uniform(5, 30, n_samples)  # m/s
    Re = np.random.uniform(50000, 500000, n_samples)  # Reynolds number
    Mach = np.random.uniform(0, 0.3, n_samples)  # Mach number
    density = np.random.uniform(1.0, 1.3, n_samples)  # kg/m^3

    # Airfoil geometry (PARSEC-like)
    thickness = np.random.uniform(0.08, 0.25, n_samples)  # t/c ratio
    camber = np.random.uniform(0, 0.05, n_samples)  # m/c ratio
    x_crest_upper = np.random.uniform(0.3, 0.6, n_samples)  # crest position
    x_crest_lower = np.random.uniform(0.3, 0.6, n_samples)

    # SMA configuration
    num_actuators = np.random.choice([1, 2, 3], n_samples)  # Number of SMA wires
    sma_activation = np.random.uniform(0, 1, n_samples)  # Activation level (0-1)
    sma_displacement = sma_activation * np.random.uniform(0.5, 2.0, n_samples)  # mm

    # === Approximate analytical relationships ===

    # Lift coefficient (simplified Liftoff formula with camber effect)
    CL = 0.1 * AoA + 2.0 * camber + 0.3 * thickness
    CL += 0.05 * sma_activation  # SMA-driven morphing increases CL slightly
    CL += np.random.normal(0, 0.15, n_samples)  # Synthetic noise

    # Drag coefficient (parasitic + induced)
    CD = 0.01 + 0.05 * thickness + 0.001 * (AoA ** 2)
    CD += 0.02 * sma_activation  # Morphing adds some drag
    CD += np.random.normal(0, 0.005, n_samples)

    # Lift-to-drag ratio
    LD = np.where(CD > 0.001, CL / CD, 10.0)

    # SMA force estimate (simplified, in Newtons)
    # Based on wire diameter, material, and activation
    wire_diameter = 0.5 + num_actuators * 0.1  # mm
    SMA_force = 100 * sma_activation * (wire_diameter ** 2) / 10
    SMA_force += np.random.normal(0, 5, n_samples)

    # Morphing angle (due to SMA actuation)
    morphing_angle = 5 * sma_activation + np.random.normal(0, 0.5, n_samples)  # degrees

    # Energy estimate (Joules, for SMA heating)
    resistance = 10 + 5 * num_actuators  # Ohms
    current = np.sqrt(np.abs(SMA_force) / 100 + 0.1)  # Amps (simplified)
    energy = (current ** 2) * resistance * (sma_activation * 10 + 1)  # J (10 seconds operation)
    energy = np.clip(energy, 0, 1000)

    # Max stress estimate (simplified, MPa)
    stress = 50 + 200 * sma_activation + 0.01 * (AoA ** 2)
    stress += np.random.normal(0, 10, n_samples)

    # Compile dataset
    df = pd.DataFrame({
        # Features
        "AoA": AoA,
        "velocity": velocity,
        "Re": Re,
        "Mach": Mach,
        "density": density,
        "thickness_tc": thickness,
        "camber_mc": camber,
        "x_crest_upper": x_crest_upper,
        "x_crest_lower": x_crest_lower,
        "num_actuators": num_actuators,
        "sma_activation": sma_activation,
        "sma_displacement": sma_displacement,
        # Targets
        "CL": np.clip(CL, -2, 2),
        "CD": np.clip(CD, 0.001, 0.2),
        "LD": np.clip(LD, 0.5, 50),
        "SMA_force": np.clip(SMA_force, 0, 1000),
        "morphing_angle": morphing_angle,
        "energy_J": energy,
        "max_stress_MPa": np.clip(stress, 0, 500),
    })

    return df


def save_dataset(df: pd.DataFrame, path: Path, metadata: dict[str, Any] | None = None) -> None:
    """Save dataset and metadata.

    Args:
        df: DataFrame to save
        path: Output path (parquet or CSV)
        metadata: Optional metadata dictionary
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.suffix == ".parquet":
        df.to_parquet(path, index=False)
    else:
        df.to_csv(path, index=False)

    # Save metadata
    if metadata is None:
        metadata = {}

    metadata.update({
        "n_rows": len(df),
        "n_cols": len(df.columns),
        "columns": list(df.columns),
        "source": "SYNTHETIC_ANALYTICAL_RELATIONSHIPS",
        "description": "Synthetic aerodynamic dataset for AeroMorphNet development.",
        "data_type": "SYNTHETIC",
        "unit_system": "SI",
        "features": [
            "AoA (degrees)",
            "velocity (m/s)",
            "Re (dimensionless)",
            "Mach (dimensionless)",
            "density (kg/m^3)",
            "thickness_tc (dimensionless)",
            "camber_mc (dimensionless)",
            "x_crest_upper (dimensionless)",
            "x_crest_lower (dimensionless)",
            "num_actuators (count)",
            "sma_activation (dimensionless, 0-1)",
            "sma_displacement (mm)",
        ],
        "targets": [
            "CL (dimensionless)",
            "CD (dimensionless)",
            "LD (dimensionless)",
            "SMA_force (N)",
            "morphing_angle (degrees)",
            "energy_J (Joules)",
            "max_stress_MPa (MPa)",
        ],
    })

    metadata_path = path.parent / f"{path.stem}_metadata.json"
    with metadata_path.open("w") as f:
        json.dump(metadata, f, indent=2, default=str)


if __name__ == "__main__":
    # Generate and save synthetic dataset
    df = generate_synthetic_aerodynamic_dataset(n_samples=500, seed=42)
    save_dataset(df, Path("data/processed/synthetic_aerodynamic_v1.parquet"))
    print(f"Generated {len(df)} synthetic samples")
    print(f"Columns: {list(df.columns)}")
    print(df.head())
