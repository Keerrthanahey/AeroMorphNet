"""Reproducible training pipeline for AeroMorphNet.

Design rules enforced here:
* the feature scaler is fitted on the TRAIN partition only (no leakage),
* splits are group-aware when a ``group`` column is present,
* the test partition is never used for early stopping or model selection,
* every artifact is written with metadata recording data source and provenance.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.ml import models as model_zoo
from app.ml.datasets import split_indices
from app.ml.evaluate import regression_metrics
from app.ml.spec import DERIVED_TARGETS, FEATURE_NAMES, TARGET_NAMES

MODEL_DIRNAME = "models"


def prepare_xy(df: pd.DataFrame, targets: list[str]) -> tuple[np.ndarray, np.ndarray]:
    missing = [c for c in FEATURE_NAMES if c not in df.columns]
    if missing:
        raise ValueError(f"dataset missing features: {missing}")
    missing_t = [t for t in targets if t not in df.columns]
    if missing_t:
        raise ValueError(f"dataset missing targets: {missing_t}")
    X = df[FEATURE_NAMES].to_numpy(dtype=np.float64)
    Y = df[targets].to_numpy(dtype=np.float64)
    return X, Y


def artifact_dir(artifacts_dir: Path, name: str, version: str) -> Path:
    d = Path(artifacts_dir) / MODEL_DIRNAME / name / version
    d.mkdir(parents=True, exist_ok=True)
    return d


def _scaler(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mean = X.mean(axis=0)
    scale = X.std(axis=0)
    scale[scale == 0] = 1.0
    return mean, scale


def list_available_targets(df: pd.DataFrame) -> list[str]:
    return [t for t in TARGET_NAMES if t in df.columns and df[t].notna().all()]


def train_model(
    family: str,
    df: pd.DataFrame,
    artifacts_dir: Path,
    name: str | None = None,
    version: str = "v1",
    seed: int = 42,
    epochs: int = 200,
    group_col: str | None = "group",
) -> dict:
    """Train a model and persist the artifact. Returns a metadata dict."""
    targets = list_available_targets(df)
    if not targets:
        raise ValueError("dataset has no usable target columns")
    name = name or family
    X, Y = prepare_xy(df, targets)

    groups = df[group_col].to_numpy() if group_col and group_col in df.columns else None
    train_idx, val_idx, test_idx = split_indices(len(df), groups=groups, seed=seed)

    mean, scale = _scaler(X[train_idx])
    Xs = (X - mean) / scale

    out = artifact_dir(artifacts_dir, name, version)
    enc_name = "torch" if family == "aeromorphnet" else "sklearn"

    if family == "aeromorphnet":
        meta = _train_torch(Xs, Y, train_idx, val_idx, test_idx, targets, out, version, seed, epochs)
    else:
        baselines = model_zoo.make_baselines()
        if family not in baselines:
            raise ValueError(f"unknown model family '{family}'. options: {list(baselines) + ['aeromorphnet']}")
        meta = _train_sklearn(baselines[family], Xs, Y, train_idx, val_idx, test_idx, targets, out)

    np.savez(out / "scaler.npz", mean=mean, scale=scale)
    meta.update(
        {
            "name": name,
            "version": version,
            "family": family,
            "encoding": enc_name,
            "features": FEATURE_NAMES,
            "targets": targets,
            "derived_targets": sorted(DERIVED_TARGETS & set(targets)),
            "n_train": int(len(train_idx)),
            "n_val": int(len(val_idx)),
            "n_test": int(len(test_idx)),
            "seed": seed,
            "group_split": bool(groups is not None),
            "source_breakdown": df["source"].value_counts().to_dict() if "source" in df.columns else {},
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "artifact_path": str(out),
        }
    )
    (out / "metadata.json").write_text(json.dumps(meta, indent=2, default=float), encoding="utf-8")
    return meta


def _train_sklearn(model, Xs, Y, tr, va, te, targets, out: Path) -> dict:
    model.fit(Xs[tr], Y[tr], targets=targets)
    joblib.dump(model, out / "model.joblib")
    metrics = _eval_metrics(model, Xs, Y, {"train": tr, "validation": va, "test": te}, targets)
    return {"checkpoint": "model.joblib", "metrics": metrics}


def _train_torch(Xs, Y, tr, va, te, targets, out: Path, version, seed, epochs) -> dict:
    if not model_zoo.torch_available():
        raise RuntimeError("PyTorch is not installed")

    import torch
    from torch import nn

    torch.manual_seed(seed)
    np.random.seed(seed)

    y_mean = Y[tr].mean(axis=0)
    y_scale = Y[tr].std(axis=0)
    y_scale[y_scale == 0] = 1.0
    Xt = torch.tensor(Xs, dtype=torch.float32)
    Yt = torch.tensor((Y - y_mean) / y_scale, dtype=torch.float32)

    model = model_zoo.AeroMorphNetTorch(n_targets=len(targets))
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.MSELoss()

    tr_t = torch.tensor(tr)
    va_t = torch.tensor(va)
    history = []
    best_val = float("inf")
    best_state = None
    patience, bad = 40, 0

    for epoch in range(epochs):
        model.train()
        opt.zero_grad()
        pred = model(Xt[tr_t])
        loss = loss_fn(pred, Yt[tr_t])
        loss.backward()
        opt.step()

        model.eval()
        with torch.no_grad():
            val_loss = loss_fn(model(Xt[va_t]), Yt[va_t]).item()
        history.append({"epoch": epoch, "train_loss": float(loss.item()), "val_loss": float(val_loss)})
        if val_loss < best_val - 1e-6:
            best_val = val_loss
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
            bad = 0
        else:
            bad += 1
            if bad >= patience:
                break

    if best_state is not None:
        model.load_state_dict(best_state)
    torch.save(model.state_dict(), out / "model.pt")
    np.savez(out / "target_scaler.npz", mean=y_mean, scale=y_scale)

    class _Wrap:
        def __init__(self, net, ym, ys):
            self.net = net
            self.ym = ym
            self.ys = ys

        def predict(self, X):
            self.net.eval()
            with torch.no_grad():
                p = self.net(torch.tensor(X, dtype=torch.float32)).numpy()
            return p * self.ys + self.ym, None

    metrics = _eval_metrics(_Wrap(model, y_mean, y_scale), Xs, Y, {"train": tr, "validation": va, "test": te}, targets)
    return {"checkpoint": "model.pt", "metrics": metrics, "history": history, "best_val_loss": best_val}


def _eval_metrics(model, Xs, Y, splits: dict[str, np.ndarray], targets: list[str]) -> dict:
    out: dict = {}
    for split_name, idx in splits.items():
        pred, _ = model.predict(Xs[idx])
        out[split_name] = regression_metrics(Y[idx], pred, targets)
    return out
