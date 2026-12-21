"""Train multiple ML models for SMA energy, strain, CL, CD, L/D."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


FEATURES = [
    "angle_of_attack", "airspeed", "air_density",
    "leading_edge_radius", "wedge_angle",
    "max_thickness", "max_thickness_location",
    "max_camber", "max_camber_location",
    "trailing_edge_angle", "trailing_edge_thickness",
    "electrical_current", "actuation_voltage", "actuation_time",
    "SMA_temperature", "actuator_length", "actuator_diameter",
    "Youngs_modulus", "Poissons_ratio", "skin_thickness",
]

TARGETS = ["SMA_energy_J", "SMA_strain_pred_target", "CL", "CD", "LD"]


def _metrics(y, pred):
    return {
        "MAE": float(mean_absolute_error(y, pred)),
        "RMSE": float(np.sqrt(mean_squared_error(y, pred))),
        "R2": float(r2_score(y, pred)),
    }


def train_all_models(dataset_path: Path, out_dir: Path, seed: int = 42) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(dataset_path)
    X = df[FEATURES].copy()
    y_dict = {t: df[t].values for t in TARGETS if t in df.columns}

    X_train, X_test, y_train_dict, y_test_dict = {}, {}, {}, {}
    for t in y_dict:
        Xtr, Xte, ytr, yte = train_test_split(X, y_dict[t], test_size=0.2, random_state=seed)
        X_train[t], X_test[t], y_train_dict[t], y_test_dict[t] = Xtr, Xte, ytr, yte

    scaler = StandardScaler()
    scaler.fit(X)
    joblib.dump(scaler, out_dir / "scaler.joblib")

    models_dir = out_dir / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    results = {}

    # Random Forest
    rf = {}
    for t in y_dict:
        m = RandomForestRegressor(n_estimators=200, random_state=seed, n_jobs=-1)
        m.fit(X_train[t], y_train_dict[t])
        rf[t] = m
        joblib.dump(m, models_dir / f"rf_{t}.joblib")
    res_rf = {}
    for t in y_dict:
        pred = rf[t].predict(X_test[t])
        res_rf[t] = _metrics(y_test_dict[t], pred)
    results["RandomForest"] = res_rf

    # Gradient Boosting
    gb = {}
    for t in y_dict:
        m = GradientBoostingRegressor(n_estimators=200, random_state=seed)
        m.fit(X_train[t], y_train_dict[t])
        gb[t] = m
        joblib.dump(m, models_dir / f"gb_{t}.joblib")
    res_gb = {}
    for t in y_dict:
        pred = gb[t].predict(X_test[t])
        res_gb[t] = _metrics(y_test_dict[t], pred)
    results["GradientBoosting"] = res_gb

    # Gaussian Process (subset)
    gpr = {}
    res_gpr = {}
    for t in y_dict:
        idx = np.random.default_rng(seed).choice(len(X_train[t]), size=min(250, len(X_train[t])), replace=False)
        Xs = X_train[t].iloc[idx]
        ys = y_train_dict[t][idx]
        sc = StandardScaler()
        Xs_s = sc.fit_transform(Xs)
        kernel = ConstantKernel(1.0) * RBF(length_scale=1.0) + WhiteKernel(noise_level=0.01)
        m = GaussianProcessRegressor(kernel=kernel, normalize_y=True, n_restarts_optimizer=0)
        m.fit(Xs_s, ys)
        gpr[t] = (m, sc, idx)
        joblib.dump(m, models_dir / f"gpr_{t}.joblib")
        joblib.dump(sc, models_dir / f"gpr_scaler_{t}.joblib")
        Xte_s = sc.transform(X_test[t])
        pred = m.predict(Xte_s)
        res_gpr[t] = _metrics(y_test_dict[t], pred)
    results["GaussianProcess"] = res_gpr

    # MLP
    mlp = {}
    res_mlp = {}
    for t in y_dict:
        sc = StandardScaler()
        Xtr_s = sc.fit_transform(X_train[t])
        m = MLPRegressor(hidden_layer_sizes=(64, 32), max_iter=400, random_state=seed)
        m.fit(Xtr_s, y_train_dict[t])
        mlp[t] = (m, sc)
        joblib.dump(m, models_dir / f"mlp_{t}.joblib")
        joblib.dump(sc, models_dir / f"mlp_scaler_{t}.joblib")
        Xte_s = sc.transform(X_test[t])
        pred = m.predict(Xte_s)
        res_mlp[t] = _metrics(y_test_dict[t], pred)
    results["MLP"] = res_mlp

    best = {}
    for t in y_dict:
        best[t] = select_best(results, t)
    results["best_per_target"] = best
    results["features"] = FEATURES
    results["targets"] = TARGETS
    results["trained_at"] = time.time()
    results["dataset_path"] = str(dataset_path)

    (out_dir / "metrics.json").write_text(json.dumps(results, indent=2))
    return results


def select_best(results, target):
    candidates = ["RandomForest", "GradientBoosting", "GaussianProcess", "MLP"]
    best_name = None
    best_r2 = -1e18
    for c in candidates:
        if c in results and target in results[c]:
            r2 = results[c][target].get("R2", -1e18)
            if r2 > best_r2:
                best_r2 = r2
                best_name = c
    return best_name or "RandomForest"
