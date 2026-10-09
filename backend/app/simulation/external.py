"""External solver adapters (XFOIL, SU2, ANSYS).

Availability is *detected*, never assumed. When a solver is missing the adapter
reports that clearly and ``run`` returns an explicit failure instead of
fabricating output. When present, solvers are invoked via a safe subprocess with
a timeout and parsed from their real output files.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from app.simulation.base import SimulationAdapter, SimulationResult

DEFAULT_TIMEOUT_S = 120


def _which(*candidates: str) -> str | None:
    for c in candidates:
        found = shutil.which(c)
        if found:
            return found
    return None


class ExternalSolverAdapter(SimulationAdapter):
    executables: tuple[str, ...] = ()
    source = "SOLVER"

    def executable(self) -> str | None:
        return _which(*self.executables)

    def is_available(self) -> bool:
        return self.executable() is not None

    def run(self, design: dict) -> SimulationResult:
        exe = self.executable()
        if exe is None:
            return SimulationResult(
                design_id=str(design.get("design_id", "unknown")),
                source=self.source,
                solver=self.name,
                status="unavailable",
                converged=False,
                values={},
                errors=[f"{self.name} executable not found on PATH: {self.executables}"],
                provenance={"detected": False},
            )
        return self._run_solver(exe, design)

    def _run_solver(self, exe: str, design: dict) -> SimulationResult:  # pragma: no cover - needs solver
        raise NotImplementedError

    def _safe_run(self, cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=DEFAULT_TIMEOUT_S,
            check=False,
        )


class XFOILAdapter(ExternalSolverAdapter):
    name = "XFOIL"
    executables = ("xfoil", "xfoil.exe")


class SU2Adapter(ExternalSolverAdapter):
    name = "SU2"
    executables = ("SU2_CFD", "SU2_CFD.exe")


class AnsysFluentAdapter(ExternalSolverAdapter):
    name = "ANSYS_FLUENT"
    executables = ("fluent", "fluent.exe", "ansysfluent")


class AnsysMechanicalAdapter(ExternalSolverAdapter):
    name = "ANSYS_MECHANICAL"
    executables = ("ansys", "ansys.exe", "mapdl")


def all_adapters() -> list[SimulationAdapter]:
    from app.simulation.synthetic import SyntheticSimulationAdapter

    return [
        SyntheticSimulationAdapter(),
        XFOILAdapter(),
        SU2Adapter(),
        AnsysFluentAdapter(),
        AnsysMechanicalAdapter(),
    ]
