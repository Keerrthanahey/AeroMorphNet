"""ML pipeline: synthetic data, training, artifact round-trip, inference."""

import numpy as np
import pytest

from app.ml import models as model_zoo
from app.ml import synthetic
from app.ml.datasets import validate_dataframe
from app.ml.inference import ModelNotFound, load_artifact
from app.ml.spec import FEATURE_NAMES
from app.ml.train import train_model


def _features_from(df):
    return {n: float(df.iloc[0][n]) for n in FEATURE_NAMES}


def test_synthetic_is_labelled_and_deterministic():
    a = synthetic.generate(60, seed=1)
    b = synthetic.generate(60, seed=1)
    assert a.equals(b)
    assert (a["source"] == "synthetic").all()
    assert (a["validation_level"] == 0).all()
    assert set(FEATURE_NAMES).issubset(a.columns)


def test_dataset_validation_detects_missing_target():
    df = synthetic.generate(40, seed=2).drop(columns=["CL"])
    errs = validate_dataframe(df)
    assert any("CL" in e for e in errs)


def test_train_sklearn_roundtrip_and_inference(tmp_path):
    df = synthetic.generate(200, seed=7)
    meta = train_model("random_forest", df, tmp_path, name="rf", seed=7)
    art = tmp_path / "models" / "rf" / "v1"
    assert (art / "model.joblib").exists()
    assert (art / "metadata.json").exists()

    loaded = load_artifact(art)
    out = loaded.predict_features(_features_from(df))
    assert set(out["predictions"]) == set(meta["targets"])
    assert all(np.isfinite(v) for v in out["predictions"].values())
    assert set(meta["source_breakdown"]) == {"synthetic"}


def test_train_torch_roundtrip(tmp_path):
    if not model_zoo.torch_available():
        pytest.skip(f"PyTorch unavailable: {model_zoo.TORCH_IMPORT_ERROR}")
    df = synthetic.generate(160, seed=3)
    meta = train_model("aeromorphnet", df, tmp_path, name="ann", epochs=6, seed=3)
    art = tmp_path / "models" / "ann" / "v1"
    assert (art / "model.pt").exists()

    loaded = load_artifact(art)
    out = loaded.predict_features(_features_from(df))
    assert len(out["predictions"]) == len(meta["targets"])


def test_feature_validation_rejects_out_of_bounds(tmp_path):
    df = synthetic.generate(80, seed=4)
    train_model("random_forest", df, tmp_path, name="rf2", seed=4)
    loaded = load_artifact(tmp_path / "models" / "rf2" / "v1")
    bad = _features_from(df)
    bad["Mach"] = 5.0
    with pytest.raises(ValueError):
        loaded.predict_features(bad)


def test_load_missing_artifact_raises(tmp_path):
    with pytest.raises(ModelNotFound):
        load_artifact(tmp_path / "does-not-exist")
