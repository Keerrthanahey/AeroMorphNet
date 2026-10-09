"""Dataset persistence, validation and leakage-safe splitting."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from app.ml.spec import FEATURE_NAMES, TARGET_NAMES


class DatasetError(ValueError):
    pass


def validate_dataframe(df: pd.DataFrame, require_targets: bool = True) -> list[str]:
    """Return a list of schema/quality problems (empty means valid)."""
    errors: list[str] = []
    missing = [c for c in FEATURE_NAMES if c not in df.columns]
    if missing:
        errors.append(f"missing feature columns: {missing}")
    if require_targets:
        missing_t = [c for c in TARGET_NAMES if c not in df.columns]
        if missing_t:
            errors.append(f"missing target columns: {missing_t}")
    if df.isnull().any().any():
        cols = df.columns[df.isnull().any()].tolist()
        errors.append(f"missing values in columns: {cols}")
    for c in FEATURE_NAMES:
        if c in df.columns and not np.issubdtype(df[c].dtype, np.number):
            errors.append(f"feature '{c}' is not numeric")
    return errors


def save_dataset(df: pd.DataFrame, path: Path, fmt: str = "csv") -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "csv":
        df.to_csv(path, index=False)
    elif fmt == "parquet":
        df.to_parquet(path, index=False)
    else:
        raise DatasetError(f"unsupported format '{fmt}'")
    return path


def load_dataset(path: Path) -> pd.DataFrame:
    path = Path(path)
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    return pd.read_csv(path)


def split_indices(
    n: int,
    groups: np.ndarray | None = None,
    test_size: float = 0.2,
    val_size: float = 0.2,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Deterministic train/val/test split. Splits by ``groups`` when provided so
    rows from one simulation sweep don't leak between partitions."""
    rng = np.random.default_rng(seed)
    if groups is not None:
        unique = np.unique(groups)
        rng.shuffle(unique)
        n_te = max(1, int(round(len(unique) * test_size)))
        n_va = max(1, int(round(len(unique) * val_size)))
        test_g = set(unique[:n_te])
        val_g = set(unique[n_te : n_te + n_va])
        train_g = set(unique[n_te + n_va :])
        test_idx = np.where(np.isin(groups, list(test_g)))[0]
        val_idx = np.where(np.isin(groups, list(val_g)))[0]
        train_idx = np.where(np.isin(groups, list(train_g)))[0]
        return train_idx, val_idx, test_idx

    idx = rng.permutation(n)
    n_te = max(1, int(round(n * test_size)))
    n_va = max(1, int(round(n * val_size)))
    test_idx = idx[:n_te]
    val_idx = idx[n_te : n_te + n_va]
    train_idx = idx[n_te + n_va :]
    return train_idx, val_idx, test_idx


def manifest_path(dataset_path: Path) -> Path:
    return Path(dataset_path).with_suffix(Path(dataset_path).suffix + ".manifest.json")


def write_manifest(dataset_path: Path, manifest: dict) -> Path:
    p = manifest_path(dataset_path)
    p.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return p
