"""Common simulation adapter interface."""

from __future__ import annotations

import abc
from dataclasses import asdict, dataclass, field


@dataclass
class SimulationResult:
    design_id: str
    source: str
    solver: str
    status: str = "completed"
    converged: bool | None = None
    validation_level: int | None = None
    values: dict = field(default_factory=dict)
    units: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    provenance: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


class SimulationAdapter(abc.ABC):
    name: str = "abstract"
    source: str = "SYNTHETIC"
    validation_level: int = 0

    @abc.abstractmethod
    def is_available(self) -> bool:
        """True only when the external solver is genuinely usable."""

    @abc.abstractmethod
    def run(self, design: dict) -> SimulationResult:
        """Execute a simulation for ``design`` and return a provenance-rich result."""

    def capabilities(self) -> dict:
        return {
            "name": self.name,
            "source": self.source,
            "validation_level": self.validation_level,
            "available": self.is_available(),
        }
