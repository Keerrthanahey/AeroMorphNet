"""Model inference service."""

import json
from pathlib import Path

import numpy as np
import torch

from app.ml.models.aeromorphnet import AeroMorphNet


class ModelInference:
    """Load and run inference with a trained model."""

    def __init__(self, model_dir: Path):
        """Initialize inference service.

        Args:
            model_dir: Directory containing model.pt, metadata.json, scaler.json
        """
        self.model_dir = Path(model_dir)
        self.device = torch.device("cpu")

        # Load metadata
        with open(self.model_dir / "metadata.json") as f:
            self.metadata = json.load(f)

        # Load scaler
        with open(self.model_dir / "scaler.json") as f:
            scaler_meta = json.load(f)

        self.x_scaler_mean = np.array(scaler_meta["x_scaler_mean"], dtype=np.float32)
        self.x_scaler_scale = np.array(scaler_meta["x_scaler_scale"], dtype=np.float32)
        self.y_scaler_mean = np.array(scaler_meta["y_scaler_mean"], dtype=np.float32)
        self.y_scaler_scale = np.array(scaler_meta["y_scaler_scale"], dtype=np.float32)

        # Load model
        self.model = AeroMorphNet(latent_dim=32, shared_dim=64).to(self.device)
        self.model.load_state_dict(torch.load(self.model_dir / "model.pt", map_location=self.device))
        self.model.eval()

    def predict(self, features: dict[str, float]) -> dict[str, float]:
        """Run inference on a single sample.

        Args:
            features: Dictionary with keys matching training features

        Returns:
            Dictionary with predictions and metadata
        """
        # Extract and order features
        feature_order = [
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

        try:
            x = np.array([features[key] for key in feature_order], dtype=np.float32).reshape(1, -1)
        except KeyError as e:
            return {
                "error": f"Missing feature: {e}",
                "available_features": feature_order,
            }

        # Scale
        x_scaled = (x - self.x_scaler_mean) / self.x_scaler_scale
        x_tensor = torch.from_numpy(x_scaled).to(self.device)

        # Split inputs
        flight = x_tensor[:, :5]
        geometry = x_tensor[:, 5:11]
        sma = x_tensor[:, 11:14]

        # Predict
        with torch.no_grad():
            outputs = self.model(flight, geometry, sma)

        # Stack predictions
        y_pred_scaled = np.array(
            [
                outputs["CL"].cpu().numpy()[0],
                outputs["CD"].cpu().numpy()[0],
                outputs["LD"].cpu().numpy()[0],
                outputs["SMA_force"].cpu().numpy()[0],
                outputs["morphing_angle"].cpu().numpy()[0],
                outputs["energy_J"].cpu().numpy()[0],
                outputs["max_stress_MPa"].cpu().numpy()[0],
            ],
            dtype=np.float32,
        ).reshape(1, -1)

        # Inverse scale
        y_pred = y_pred_scaled * self.y_scaler_scale + self.y_scaler_mean

        target_order = ["CL", "CD", "LD", "SMA_force", "morphing_angle", "energy_J", "max_stress_MPa"]

        predictions = {key: float(y_pred[0, i]) for i, key in enumerate(target_order)}

        # Add metadata
        predictions["model_version"] = self.metadata.get("version", "unknown")
        predictions["dataset_source"] = self.metadata["feature_schema"].get("dataset_source", "unknown")
        predictions["model_type"] = self.metadata.get("model_type", "unknown")

        return predictions


def load_model(model_dir: Path) -> ModelInference | None:
    """Load a model if it exists and is valid."""
    try:
        return ModelInference(model_dir)
    except FileNotFoundError as e:
        print(f"Model not found: {e}")
        return None
    except Exception as e:
        print(f"Error loading model: {e}")
        return None
