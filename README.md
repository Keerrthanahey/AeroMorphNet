# AeroMorphNet

AeroMorphNet: **AI-Driven Aerodynamic and SMA Morphing Optimization Network**

> Intelligence for Adaptive Wings.

## Research Objective

AeroMorphNet builds a surrogate-assisted, ANSYS-validated computational framework to determine optimal SMA actuator locations, configurations, activation, displacement, morphing angle and PARSEC airfoil parameters for given flight conditions. The primary objective is to **maximize aerodynamic efficiency (L/D)** while constraining drag, SMA energy, structural deformation, stress and fatigue.

The system implements a **surrogate-assisted ANSYS optimization loop**:

1. AeroMorphNet AI predicts performance from flight condition, wing geometry (PARSEC), SMA configuration and structural/aerodynamic state.
2. PSO explores the design space to propose candidate designs.
3. Candidates are evaluated via ANSYS CFD/FEA (or reduced-order/XFOIL/SU2) to produce high-fidelity results.
4. True results enter the dataset with strict provenance.
5. Active learning retrains the surrogate; uncertainty estimation guides which candidates go to expensive simulations.

## Reference

Bourisli, R., Ibrahim, N., Alajmi, M. (2025). "Morphing and control of airfoils for optimum lift-to-drag ratio using shape-memory alloy with particle swarm optimization of PARSEC parameters", *Engineering Applications of Computational Fluid Mechanics*. DOI: [10.1080/19942060.2025.2525904](https://doi.org/10.1080/19942060.2025.2525904)

NACA 2411 reference values (for validation context only; **do not** fabricate a full dataset):
- Z_up = 0.07912 (orig), 0.07966 (opt)
- Z_xxup = -0.6448 (orig), -0.6473 (opt)
- Z_lo = -0.03379 (orig), -0.03200 (opt)
- Z_xxlo = 0.6748 (orig), 0.6800 (opt)

## Modes

- **DEMO/SYNTHETIC** — Reduced-order models; works with zero ANSYS dependencies.
- **XFOIL/SU2** — Open-source simulation for intermediate fidelity.
- **ANSYS** — High-fidelity CFD + FEA via file exchange or PyAnsys (when available).

Every result must display **DATA SOURCE** and **VALIDATION LEVEL**. Claims like "AI optimized", "ANSYS validated", or "experimental" are **never** made unless the underlying data actually exists.

## Validation Levels

| Level | Description |
|---|---|
| 0 | Analytical |
| 1 | Reduced-order |
| 2 | XFOIL |
| 3 | SU2 |
| 4 | ANSYS CFD |
| 5 | ANSYS CFD + FEA |
| 6 | Experimental |

## Repository Structure

```
AeroMorphNet/
├── backend/        # FastAPI + SQLAlchemy + Celery + schemas API
├── frontend/       # Next.js 15 + TypeScript + Tailwind + shadcn/ui + Framer Motion
├── ml/             # PyTorch models, baselines, datasets
├── simulation/     # PARSEC, SMA, PSO, reduced-order models
├── ansys_bridge/   # File-exchange bridge (Windows-friendly) + optional PyAnsys
├── schemas/        # Shared JSON schemas (design, simulation result, optimization)
├── docs/           # Architecture, ML, ANSYS integration, methodology, etc.
├── tests/          # Test suites (backend/frontend)
├── data/           # raw/processed/ansys/experimental/synthetic + metadata
└── exchange/       # incoming/running/completed/failed for ANSYS file I/O
```

## Shared Contract

`schemas/design_schema.json` — defines the canonical design exchanged with ANSYS (PARSEC, SMA positions/activation/displacement, morphing angle, flight condition).

`schemas/simulation_result_schema.json` — result contract with mandatory provenance (`source`, `status`, `converged`, `timestamp`, `validation_level`). Rejects unknown source labels.

`schemas/optimization_result_schema.json` — optimization run output; `method` must reflect what was actually executed.

## Getting Started

### Backend

```bash
cd backend
python -m venv ../.venv
../.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt
../.venv/Scripts/python -m pytest
../.venv/Scripts/uvicorn app.main:app --reload --port 8000
```

API: `http://localhost:8000/api/health`, `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm run dev  # or npm run build --webpack
```

## ANSYS Integration

Implemented in two phases:
1. **File-based (primary)** — AeroMorphNet writes `exchange/incoming/design_*.json`; ANSYS reads it, runs CFD/FEA, writes `exchange/completed/design_*_result.json`. Safe, independent.
2. **Live (optional)** — PyMechanical/PyWorkbench/PyOptiSLang via adapters. Never required.

See `docs/ANSYS_INTEGRATION.md` (placeholder to be expanded as integration matures).

## Development Principles

- **No fabricated results** — synthetic/reduced-order only; ANSYS/experimental only when actually produced.
- **Explicit provenance** — every scientific row stores `design_id`, `source`, `model_version`, `simulation_version`, `geometry_version`, `ansys_version`, `solver`, `converged`, `validation_level`.
- **Fail closed** — unknown fields rejected by JSON Schema; integrations show `NOT CONNECTED` when unavailable.
- **Research reproducibility** — Parquet + manifest, immutable exchange files, versioned models.
- **Phased implementation** — Phase 1 complete (scaffolding + schemas + backend + frontend). Next: Phase 2 (PARSEC engine).

## License

TBD (research use).
