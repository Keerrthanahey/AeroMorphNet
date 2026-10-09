"""PyTorch multi-input, multi-output neural network for aeromorphic prediction."""

import torch
import torch.nn as nn
from typing import Optional


class FlightConditionEncoder(nn.Module):
    """Encodes flight conditions (AoA, velocity, Re, Mach, density)."""

    def __init__(self, latent_dim: int = 32):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(5, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, latent_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.layers(x)


class GeometryEncoder(nn.Module):
    """Encodes airfoil geometry (thickness, camber, crest positions)."""

    def __init__(self, latent_dim: int = 32):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(6, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, latent_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.layers(x)


class SMAEncoder(nn.Module):
    """Encodes SMA actuator configuration."""

    def __init__(self, latent_dim: int = 32):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(3, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, latent_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.layers(x)


class AeroMorphNet(nn.Module):
    """Multi-input, multi-output neural network for aeromorphic prediction.

    Inputs:
      - Flight conditions: AoA, velocity, Re, Mach, density
      - Geometry: thickness, camber, x_crest_upper, x_crest_lower, etc.
      - SMA: num_actuators, sma_activation, sma_displacement

    Outputs:
      - CL, CD, LD (aerodynamic)
      - SMA_force, morphing_angle, energy (actuation)
      - max_stress (structural)
    """

    def __init__(self, latent_dim: int = 32, shared_dim: int = 64):
        super().__init__()

        # Encoders
        self.flight_encoder = FlightConditionEncoder(latent_dim)
        self.geometry_encoder = GeometryEncoder(latent_dim)
        self.sma_encoder = SMAEncoder(latent_dim)

        # Shared representation
        self.shared_layers = nn.Sequential(
            nn.Linear(latent_dim * 3, shared_dim),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(shared_dim, shared_dim),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(shared_dim, shared_dim),
            nn.ReLU(),
        )

        # Output heads
        self.aerodynamic_head = nn.Sequential(
            nn.Linear(shared_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 3),  # CL, CD, LD
        )

        self.actuation_head = nn.Sequential(
            nn.Linear(shared_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 3),  # SMA_force, morphing_angle, energy
        )

        self.structural_head = nn.Sequential(
            nn.Linear(shared_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 1),  # max_stress
        )

    def forward(
        self,
        flight: torch.Tensor,
        geometry: torch.Tensor,
        sma: torch.Tensor,
    ) -> dict[str, torch.Tensor]:
        """Forward pass.

        Args:
            flight: (batch, 5) - flight conditions
            geometry: (batch, 6) - geometry parameters
            sma: (batch, 3) - SMA configuration

        Returns:
            Dictionary of output tensors
        """
        # Encode inputs
        flight_feat = self.flight_encoder(flight)
        geom_feat = self.geometry_encoder(geometry)
        sma_feat = self.sma_encoder(sma)

        # Concatenate
        combined = torch.cat([flight_feat, geom_feat, sma_feat], dim=1)

        # Shared representation
        shared = self.shared_layers(combined)

        # Output heads
        aerodynamic = self.aerodynamic_head(shared)
        actuation = self.actuation_head(shared)
        structural = self.structural_head(shared)

        return {
            "CL": aerodynamic[:, 0],
            "CD": aerodynamic[:, 1],
            "LD": aerodynamic[:, 2],
            "SMA_force": actuation[:, 0],
            "morphing_angle": actuation[:, 1],
            "energy_J": actuation[:, 2],
            "max_stress_MPa": structural[:, 0],
        }


def create_model(latent_dim: int = 32, shared_dim: int = 64) -> AeroMorphNet:
    """Create and return a new AeroMorphNet model."""
    return AeroMorphNet(latent_dim=latent_dim, shared_dim=shared_dim)
