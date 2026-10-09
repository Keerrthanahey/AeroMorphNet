"""Training pipeline for AeroMorphNet models."""

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch.utils.data import DataLoader, TensorDataset

from app.ml.models.aeromorphnet import AeroMorphNet


class TrainingConfig:
    """Training configuration."""

    def __init__(
        self,
        epochs: int = 50,
        batch_size: int = 32,
        learning_rate: float = 0.001,
        weight_decay: float = 0.0001,
        test_size: float = 0.2,
        val_size: float = 0.2,
        seed: int = 42,
    ):
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.weight_decay = weight_decay
        self.test_size = test_size
        self.val_size = val_size
        self.seed = seed


def load_dataset(path: Path) -> pd.DataFrame:
    """Load dataset from parquet or CSV."""
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    return pd.read_csv(path)


def prepare_data(
    df: pd.DataFrame,
    config: TrainingConfig,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Prepare training/validation/test splits and scalers.

    Returns:
        (data_dict, metadata_dict)
    """
    np.random.seed(config.seed)
    torch.manual_seed(config.seed)

    # Feature columns
    feature_cols = [
        "AoA",
        "velocity",
        "Re",
        "Mach",
        "density",
        "thickness_tc",
        "camber_mc",
        "x_crest_upper",
        "x_crest_lower",
        "num_actuators",
        "sma_activation",
        "sma_displacement",
    ]

    # Target columns
    target_cols = ["CL", "CD", "LD", "SMA_force", "morphing_angle", "energy_J", "max_stress_MPa"]

    X = df[feature_cols].values.astype(np.float32)
    y = df[target_cols].values.astype(np.float32)

    # Split into train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=config.test_size, random_state=config.seed
    )

    # Split train into train/val
    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train, test_size=config.val_size, random_state=config.seed
    )

    # Fit scalers on training data only
    x_scaler = StandardScaler()
    y_scaler = StandardScaler()

    X_train_scaled = x_scaler.fit_transform(X_train)
    X_val_scaled = x_scaler.transform(X_val)
    X_test_scaled = x_scaler.transform(X_test)

    y_train_scaled = y_scaler.fit_transform(y_train)
    y_val_scaled = y_scaler.transform(y_val)
    y_test_scaled = y_scaler.transform(y_test)

    # Convert to tensors
    X_train_t = torch.from_numpy(X_train_scaled)
    y_train_t = torch.from_numpy(y_train_scaled)
    X_val_t = torch.from_numpy(X_val_scaled)
    y_val_t = torch.from_numpy(y_val_scaled)
    X_test_t = torch.from_numpy(X_test_scaled)
    y_test_t = torch.from_numpy(y_test_scaled)

    data_dict = {
        "X_train": X_train_t,
        "y_train": y_train_t,
        "X_val": X_val_t,
        "y_val": y_val_t,
        "X_test": X_test_t,
        "y_test": y_test_t,
        "x_scaler": x_scaler,
        "y_scaler": y_scaler,
    }

    metadata_dict = {
        "feature_cols": feature_cols,
        "target_cols": target_cols,
        "train_size": len(X_train),
        "val_size": len(X_val),
        "test_size": len(X_test),
    }

    return data_dict, metadata_dict


def train_epoch(
    model: AeroMorphNet,
    train_loader: DataLoader,
    criterion: nn.MSELoss,
    optimizer: torch.optim.Adam,
    device: torch.device,
) -> float:
    """Train for one epoch."""
    model.train()
    total_loss = 0
    for X_batch, y_batch in train_loader:
        X_batch = X_batch.to(device)
        y_batch = y_batch.to(device)

        # Split inputs
        flight = X_batch[:, :5]
        geometry = X_batch[:, 5:11]
        sma = X_batch[:, 11:14]

        # Forward pass
        outputs = model(flight, geometry, sma)
        y_pred = torch.stack(
            [outputs["CL"], outputs["CD"], outputs["LD"], outputs["SMA_force"], outputs["morphing_angle"], outputs["energy_J"], outputs["max_stress_MPa"]],
            dim=1,
        )

        loss = criterion(y_pred, y_batch)

        # Backward
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        total_loss += loss.item()

    return total_loss / len(train_loader)


def validate(
    model: AeroMorphNet,
    val_loader: DataLoader,
    criterion: nn.MSELoss,
    device: torch.device,
) -> float:
    """Validate the model."""
    model.eval()
    total_loss = 0
    with torch.no_grad():
        for X_batch, y_batch in val_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            flight = X_batch[:, :5]
            geometry = X_batch[:, 5:11]
            sma = X_batch[:, 11:14]

            outputs = model(flight, geometry, sma)
            y_pred = torch.stack(
                [outputs["CL"], outputs["CD"], outputs["LD"], outputs["SMA_force"], outputs["morphing_angle"], outputs["energy_J"], outputs["max_stress_MPa"]],
                dim=1,
            )

            loss = criterion(y_pred, y_batch)
            total_loss += loss.item()

    return total_loss / len(val_loader)


def train_model(
    dataset_path: Path,
    output_dir: Path,
    config: TrainingConfig = None,
    device: str = "cpu",
) -> dict[str, Any]:
    """Train the AeroMorphNet model.

    Returns:
        Dictionary with training metrics and artifact paths
    """
    if config is None:
        config = TrainingConfig()

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Load dataset
    df = load_dataset(dataset_path)

    # Prepare data
    data_dict, metadata_dict = prepare_data(df, config)

    # Create dataloaders
    train_dataset = TensorDataset(data_dict["X_train"], data_dict["y_train"])
    val_dataset = TensorDataset(data_dict["X_val"], data_dict["y_val"])
    test_dataset = TensorDataset(data_dict["X_test"], data_dict["y_test"])

    train_loader = DataLoader(train_dataset, batch_size=config.batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=config.batch_size)
    test_loader = DataLoader(test_dataset, batch_size=config.batch_size)

    # Create model
    device_obj = torch.device(device)
    model = AeroMorphNet(latent_dim=32, shared_dim=64).to(device_obj)

    # Loss and optimizer
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay)

    # Train
    train_losses = []
    val_losses = []
    best_val_loss = float("inf")

    for epoch in range(config.epochs):
        train_loss = train_epoch(model, train_loader, criterion, optimizer, device_obj)
        val_loss = validate(model, val_loader, criterion, device_obj)

        train_losses.append(train_loss)
        val_losses.append(val_loss)

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            # Save best model
            torch.save(model.state_dict(), output_dir / "best_model.pt")

        if (epoch + 1) % 10 == 0:
            print(f"Epoch {epoch+1}: train_loss={train_loss:.4f}, val_loss={val_loss:.4f}")

    # Evaluate on test set
    model.load_state_dict(torch.load(output_dir / "best_model.pt"))
    test_loss = validate(model, test_loader, criterion, device_obj)

    # Save final model
    torch.save(model.state_dict(), output_dir / "model.pt")

    # Save metadata
    metadata = {
        "model_type": "AeroMorphNet",
        "version": "1.0",
        "config": vars(config),
        "metrics": {
            "train_losses": train_losses,
            "val_losses": val_losses,
            "best_val_loss": float(best_val_loss),
            "test_loss": float(test_loss),
        },
        "feature_schema": metadata_dict,
        "scaler_path": str(output_dir / "scaler.json"),
    }

    with open(output_dir / "metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    # Save scalers
    scaler_meta = {
        "x_scaler_mean": data_dict["x_scaler"].mean_.tolist(),
        "x_scaler_scale": data_dict["x_scaler"].scale_.tolist(),
        "y_scaler_mean": data_dict["y_scaler"].mean_.tolist(),
        "y_scaler_scale": data_dict["y_scaler"].scale_.tolist(),
    }

    with open(output_dir / "scaler.json", "w") as f:
        json.dump(scaler_meta, f)

    return {
        "model_path": str(output_dir / "model.pt"),
        "metadata_path": str(output_dir / "metadata.json"),
        "scaler_path": str(output_dir / "scaler.json"),
        "metrics": metadata["metrics"],
    }
