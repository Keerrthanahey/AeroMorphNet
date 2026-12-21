"""ML/SMA orchestration service."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.gaussian_process import GaussianProcessRegressor

from app.config import get_settings
from app.ml.flight_modes import get_mode
from app.ml.lhs_dataset import generate_dataset
from app.ml.parsec_morphing import compute_aero_coeffs
from app.ml.sma_physics import electrical_energy_j
from app.ml.surrogate_trainer import FEATURES, TARGETS, select_best, train_all_models


class MLSMAService:
    def __init__(self, base_dir: Path | None = None):
        settings = get_settings()
        self.base = base_dir or (settings.artifacts_dir / "sma_ml")
        self.data_dir = settings.data_dir
        self.dataset_path = self.data_dir / "ml_dataset.csv"
        self.meta_path = self.data_dir / "ml_dataset.meta.json"
        self.models_dir = self.base / "models"
        self.metrics_path = self.base / "metrics.json"
        self.status_path = self.base / "status.json"
        self._status = "idle"
        self._last_error = None

    def dataset_stats(self) -> dict[str, Any]:
        if not self.dataset_path.exists():
            return {"exists": False}
        df = pd.read_csv(self.dataset_path)
        meta = {}
        if self.meta_path.exists():
            meta = json.loads(self.meta_path.read_text())
        return {
            "exists": True,
            "rows": len(df),
            "columns": len(df.columns),
            "features_count": len(FEATURES),
            "targets_present": [t for t in TARGETS if t in df.columns],
            "feature_ranges": {c: {"min": float(df[c].min()), "max": float(df[c].max())} for c in FEATURES if c in df.columns},
            "target_ranges": {t: {"min": float(df[t].min()), "max": float(df[t].max())} for t in TARGETS if t in df.columns},
            "missing_values": int(df.isna().sum().sum()),
            "meta": meta,
            "path": str(self.dataset_path),
        }

    def generate_dataset(self, n_samples: int = 1500, seed: int = 42, flight_modes: list[str] | None = None) -> dict[str, Any]:
        df, meta = generate_dataset(n_samples=n_samples, seed=seed, flight_modes=flight_modes, save_path=self.dataset_path)
        return {"rows": len(df), "path": str(self.dataset_path), "meta": meta.__dict__}

    def train(self, seed: int = 42) -> dict[str, Any]:
        self._status = "training"
        self._last_error = None
        try:
            if not self.dataset_path.exists():
                self.generate_dataset(n_samples=1500, seed=seed)
            results = train_all_models(self.dataset_path, self.base, seed=seed)
            self._status = "trained"
            status = {
                "status": self._status,
                "trained_at": time.time(),
                "dataset_size": self.dataset_stats().get("rows"),
                "models": list(results.keys()),
                "best_per_target": results.get("best_per_target"),
                "metrics": {k: v for k, v in results.items() if k not in ("features", "targets")},
            }
            self.status_path.write_text(json.dumps(status, indent=2))
            return status
        except Exception as e:
            self._status = "failed"
            self._last_error = str(e)
            status = {"status": self._status, "error": self._last_error}
            self.status_path.write_text(json.dumps(status, indent=2))
            raise

    def status(self) -> dict[str, Any]:
        if self.status_path.exists():
            s = json.loads(self.status_path.read_text())
            s["models_dir"] = str(self.models_dir)
            s["dataset_exists"] = self.dataset_path.exists()
            return s
        return {"status": self._status, "dataset_exists": self.dataset_path.exists(), "models_dir": str(self.models_dir)}

    def models_list(self) -> dict[str, Any]:
        if self.metrics_path.exists():
            m = json.loads(self.metrics_path.read_text())
            return {"available": True, "metrics": m, "best_per_target": m.get("best_per_target")}
        return {"available": False}

    def _get_best_name(self, target):
        if self.metrics_path.exists():
            m = json.loads(self.metrics_path.read_text())
            b = m.get("best_per_target", {})
            return b.get(target, "RandomForest")
        return "RandomForest"

    def predict(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.models_dir.exists():
            raise RuntimeError("Models not trained. Call POST /api/ml/train first.")
        X = np.array([[payload[f] for f in FEATURES]], dtype=float)
        out = {}
        for target in ["SMA_energy_J", "SMA_strain_pred_target", "CL", "CD", "LD"]:
            best = self._get_best_name(target)
            try:
                if best == "GaussianProcess":
                    m = joblib.load(self.models_dir / f"gpr_{target}.joblib")
                    sc = joblib.load(self.models_dir / f"gpr_scaler_{target}.joblib")
                    pred, std = m.predict(sc.transform(X), return_std=True)
                    out[target] = float(pred[0])
                    if target not in out:
                        pass
                elif best == "MLP":
                    m = joblib.load(self.models_dir / f"mlp_{target}.joblib")
                    sc = joblib.load(self.models_dir / f"mlp_scaler_{target}.joblib")
                    pred = m.predict(sc.transform(X))
                    out[target] = float(pred[0])
                elif best == "GradientBoosting":
                    m = joblib.load(self.models_dir / f"gb_{target}.joblib")
                    pred = m.predict(X)
                    out[target] = float(pred[0])
                else:
                    m = joblib.load(self.models_dir / f"rf_{target}.joblib")
                    pred = m.predict(X)
                    out[target] = float(pred[0])
            except Exception:
                # fallback to RF
                m = joblib.load(self.models_dir / f"rf_{target}.joblib")
                pred = m.predict(X)
                out[target] = float(pred[0])
                best = "RandomForest"

        energy = out["SMA_energy_J"]
        strain = out["SMA_strain_pred_target"]
        cl = out["CL"]
        cd = max(1e-9, out["CD"])
        ld = cl / cd
        mode = get_mode(payload.get("flight_mode", "cruise"))
        # objective: aerodynamic_weight*norm(LD) - energy_weight*norm(E)
        score = mode.aerodynamic_weight * (ld / 25.0) - mode.energy_weight * (energy / 200.0)
        return {
            "predicted_energy": energy,
            "predicted_strain": strain,
            "predicted_CL": cl,
            "predicted_CD": cd,
            "predicted_LD": ld,
            "objective_score": score,
            "model_used": best,
            # Confidence is not computed by these tree/MLP models; report it honestly.
            "confidence": None,
            "confidence_note": "No calibrated uncertainty is computed for this model family.",
            "flight_mode": mode.name,
        }

    def optimize(self, payload: dict[str, Any]) -> dict[str, Any]:
        from app.ml.pso_optimizer import run_pso

        mode = get_mode(payload.get("flight_mode", "cruise"))
        res = run_pso(self, payload, mode)
        return res
