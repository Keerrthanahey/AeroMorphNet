"""Inference service: load a saved artifact and run real predictions.

A checkpoint written by :mod:`app.ml.train` can be loaded in a fresh process.
Inference never retrains; it loads the persisted scaler and model weights, so
predictions are reproducible given the same inputs.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np

from app.ml import models as model_zoo
from app.ml.spec import FEATURE_NAMES, validate_features


class ModelNotFound(FileNotFoundError):
    pass


@dataclass
class LoadedModel:
    path: Path
    family: str
    targets: list[str]
    metadata: dict
    _predict_impl: object = field(repr=False)
    _mc_dropout: bool = False

    def predict_raw(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray | None]:
        return self._predict_impl(X)  # type: ignore[misc]

    def predict_features(self, features: dict) -> dict:
        errors = validate_features(features)
        if errors:
            raise ValueError("; ".join(errors))
        x = np.array([[features[n] for n in FEATURE_NAMES]], dtype=np.float64)
        mean, std = self.predict_raw(x)
        out = {"targets": self.targets, "predictions": {}, "units": self.metadata.get("units", {})}
        for j, t in enumerate(self.targets):
            out["predictions"][t] = float(mean[0, j])
        if std is not None:
            out["prediction_std"] = {t: float(std[0, j]) for j, t in enumerate(self.targets)}
        return out


def load_artifact(path: str | Path) -> LoadedModel:
    path = Path(path)
    meta_file = path / "metadata.json"
    if not meta_file.exists():
        raise ModelNotFound(f"no metadata.json in {path}")
    meta = json.loads(meta_file.read_text(encoding="utf-8"))
    family = meta.get("family", "unknown")
    targets = meta.get("targets", [])
    enc = meta.get("encoding", "sklearn")

    scaler = np.load(path / "scaler.npz")
    mean, scale = scaler["mean"], scaler["scale"]

    def _sk(X_raw: np.ndarray):
        model = joblib.load(path / "model.joblib")
        Xs = (X_raw - mean) / scale
        return model.predict(Xs)

    def _torch(X_raw: np.ndarray):
        if not model_zoo.torch_available():
            raise RuntimeError("PyTorch is not installed")
        import torch

        ts = np.load(path / "target_scaler.npz")
        ym, ys = ts["mean"], ts["scale"]
        net = model_zoo.AeroMorphNetTorch(n_targets=len(targets))
        net.load_state_dict(torch.load(path / "model.pt", map_location="cpu"))
        net.eval()
        Xs = (X_raw - mean) / scale
        with torch.no_grad():
            p = net(torch.tensor(Xs, dtype=torch.float32)).numpy()
        return p * ys + ym, None

    impl = _torch if enc == "torch" else _sk
    return LoadedModel(path=path, family=family, targets=targets, metadata=meta, _predict_impl=impl)
