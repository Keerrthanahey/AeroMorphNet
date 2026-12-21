"""Model implementations: sklearn baselines and the AeroMorphNet PyTorch net.

Every model exposes ``fit(X, Y)`` and ``predict(X) -> (mean, std_or_None)`` where
``X`` is ``(n_samples, n_features)`` and ``Y`` is ``(n_samples, n_targets)``.
"""

from __future__ import annotations

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, RBF, WhiteKernel
from sklearn.neural_network import MLPRegressor

from app.ml.spec import DERIVED_TARGETS, FEATURE_NAMES, TARGET_NAMES


class SklearnMultiTarget:
    """One sklearn estimator per target, with an optional predictive std."""

    def __init__(self, name: str, factory):
        self.name = name
        self.factory = factory
        self.models: list = []
        self.targets: list[str] = []

    def fit(self, X: np.ndarray, Y: np.ndarray, targets: list[str] | None = None) -> "SklearnMultiTarget":
        self.targets = list(targets) if targets else TARGET_NAMES[: Y.shape[1]]
        self.models = []
        for j in range(Y.shape[1]):
            est = self.factory()
            est.fit(X, Y[:, j])
            self.models.append(est)
        return self

    def predict(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray | None]:
        preds = np.column_stack([m.predict(X) for m in self.models])
        stds = None
        if all(isinstance(m, RandomForestRegressor) for m in self.models):
            stds = np.column_stack(
                [np.std([t.predict(X) for t in m.estimators_], axis=0) for m in self.models]
            )
        elif all(isinstance(m, GaussianProcessRegressor) for m in self.models):
            stds = np.column_stack([m.predict(X, return_std=True)[1] for m in self.models])
        return preds, stds


# Module-level factories so fitted estimators (and the multi-target wrapper)
# remain picklable by joblib. Lambdas/closures would break artifact serialization.
def _make_random_forest() -> RandomForestRegressor:
    return RandomForestRegressor(n_estimators=60, random_state=42, n_jobs=-1)


def _make_gradient_boosting() -> GradientBoostingRegressor:
    return GradientBoostingRegressor(random_state=42)


def _make_mlp() -> MLPRegressor:
    return MLPRegressor(
        hidden_layer_sizes=(64, 64), max_iter=500, random_state=42, early_stopping=True
    )


def _make_gaussian_process() -> GaussianProcessRegressor:
    return GaussianProcessRegressor(
        kernel=ConstantKernel(1.0) * RBF(length_scale=1.0) + WhiteKernel(noise_level=1e-3),
        normalize_y=True,
        random_state=42,
        n_restarts_optimizer=0,
    )


def make_baselines() -> dict[str, SklearnMultiTarget]:
    return {
        "random_forest": SklearnMultiTarget("random_forest", _make_random_forest),
        "gradient_boosting": SklearnMultiTarget("gradient_boosting", _make_gradient_boosting),
        "mlp": SklearnMultiTarget("mlp", _make_mlp),
        "gaussian_process": SklearnMultiTarget("gaussian_process", _make_gaussian_process),
    }


# --------------------------------------------------------------------------
# PyTorch multi-head surrogate
# --------------------------------------------------------------------------

TORCH_IMPORT_ERROR: str | None = None
try:  # torch is optional at import time so the API can start without it
    import torch
    from torch import nn

    TORCH_AVAILABLE = True
except Exception as exc:  # pragma: no cover - depends on the environment
    torch = None  # type: ignore
    nn = None  # type: ignore
    TORCH_AVAILABLE = False
    TORCH_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


# feature groups (indices into FEATURE_NAMES)
FLIGHT = ["AoA_deg", "Re", "Mach"]
PARSEC = ["Z_up", "Z_xxup", "Z_lo", "Z_xxlo"]
SMA = ["SMA_activation", "SMA_displacement", "morphing_angle_deg"]


def _group_indices(names: list[str]) -> list[int]:
    return [FEATURE_NAMES.index(n) for n in names]


if TORCH_AVAILABLE:

    class Encoder(nn.Module):
        def __init__(self, in_dim: int, out_dim: int = 32):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_dim, out_dim),
                nn.ReLU(),
                nn.Linear(out_dim, out_dim),
                nn.ReLU(),
            )

        def forward(self, x):  # noqa: D102
            return self.net(x)

    class AeroMorphNetTorch(nn.Module):
        """Multi-input, multi-head surrogate.

        Encoders are genuinely used: each produces a latent vector that is
        concatenated into the shared trunk. No pass-through placeholder layers.
        """

        def __init__(self, n_targets: int, dropout: float = 0.1, latent: int = 32):
            super().__init__()
            self.flight_idx = _group_indices(FLIGHT)
            self.parsec_idx = _group_indices(PARSEC)
            self.sma_idx = _group_indices(SMA)
            self.flight_enc = Encoder(len(FLIGHT), latent)
            self.parsec_enc = Encoder(len(PARSEC), latent)
            self.sma_enc = Encoder(len(SMA), latent)
            trunk_in = latent * 3
            self.trunk = nn.Sequential(
                nn.Linear(trunk_in, 64),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(64, 64),
                nn.ReLU(),
            )
            self.head_aero = nn.Linear(64, 3)       # CL, CD, LD
            self.head_struct = nn.Linear(64, 2)     # stress, deformation
            self.head_energy = nn.Linear(64, 1)     # energy
            self.n_targets = n_targets

        def forward(self, x):
            f = self.flight_enc(x[:, self.flight_idx])
            p = self.parsec_enc(x[:, self.parsec_idx])
            s = self.sma_enc(x[:, self.sma_idx])
            h = self.trunk(torch.cat([f, p, s], dim=-1))
            out = torch.cat([self.head_aero(h), self.head_struct(h), self.head_energy(h)], dim=-1)
            return out[:, : self.n_targets]


def torch_available() -> bool:
    return TORCH_AVAILABLE


__all__ = [
    "SklearnMultiTarget",
    "make_baselines",
    "AeroMorphNetTorch",
    "torch_available",
    "TORCH_AVAILABLE",
    "DERIVED_TARGETS",
]
