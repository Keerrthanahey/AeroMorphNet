# AeroMorphNet

**AI-Driven Aerodynamic and Shape Memory Alloy (SMA) Morphing Optimization Network**

AeroMorphNet is a full-stack research and engineering platform for exploring adaptive wing concepts. It brings together parameterized airfoil geometry, SMA actuation modelling, machine-learning-assisted aerodynamic prediction, optimization workflows, simulation integrations, and experiment management.

> **Development status:** Alpha. The platform is under active development. Treat generated datasets and surrogate predictions as research/development outputs until they have been validated against suitable experimental measurements or trusted high-fidelity solver results.

## What the platform covers

- **Airfoil design:** Generate and work with parameterized airfoil geometries, including NACA and PARSEC-based workflows.
- **SMA actuation:** Configure actuator parameters and explore temperature-, time-, strain-, force-, and energy-related estimates.
- **ML-assisted prediction:** Build datasets and train surrogate models for SMA and aerodynamic quantities, including lift coefficient (CL), drag coefficient (CD), and lift-to-drag ratio (L/D).
- **Optimization:** Explore design optimization workflows, including Particle Swarm Optimization (PSO).
- **Simulation integration:** Manage simulation adapters and ANSYS exchange workflows. External solver execution depends on the relevant software, installation, licensing, and bridge configuration.
- **Digital-twin and research workspaces:** Organize designs, models, datasets, predictions, simulations, and experiments through the web interface.

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript |
| UI and visualization | Tailwind CSS, Framer Motion, Three.js, React Three Fiber, Recharts |
| Backend | Python, FastAPI, Pydantic |
| Data and persistence | SQLAlchemy, Alembic, SQLite for local development; PostgreSQL support |
| Scientific computing | NumPy, pandas, PyArrow |
| ML and optimization | Surrogate-model workflows, scikit-learn-based model training, PSO |
| API documentation | OpenAPI, Swagger UI, ReDoc |

## Architecture

```text
┌──────────────────────────────────────────────┐
│              Next.js Frontend                │
│     Design · SMA · AI Lab · Research         │
│     Models · Datasets · Predictions          │
└──────────────────────┬───────────────────────┘
                       │ HTTP / REST
                       ▼
┌──────────────────────────────────────────────┐
│                FastAPI Backend               │
│                                              │
│  Airfoils       Designs       SMA            │
│  Predictions    Optimization  Simulations    │
│  Datasets       Models        Training       │
│  Experiments    ANSYS bridge  ML + SMA       │
└───────────────┬───────────────────┬──────────┘
                │                   │
                ▼                   ▼
       SQL database          Solver / file exchange
       SQLite or             ANSYS and other
       PostgreSQL            configured adapters
```

## Repository structure

```text
AeroMorphNet/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/       # REST API route modules
│   │   ├── ml/               # ML, SMA physics and optimization logic
│   │   ├── services/         # Application services
│   │   ├── config.py         # Backend settings
│   │   ├── db.py             # Database setup
│   │   └── main.py           # FastAPI application
│   ├── alembic/              # Database migrations
│   ├── scripts/              # Development and pipeline checks
│   ├── tests/                # Backend tests
│   └── requirements.txt
├── data/                     # Dataset files and metadata
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js routes and workspaces
│   │   ├── components/       # Shared UI components
│   │   └── lib/              # API client and frontend utilities
│   └── package.json
├── QUICKSTART.md
└── README.md
```

## Getting started

### Prerequisites

- Python 3.11 or newer
- Node.js 20 or newer
- npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Keerrthanahey/AeroMorphNet.git
cd AeroMorphNet
```

### 2. Set up the backend

**Windows PowerShell**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation for the current terminal, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure the backend

Review the backend settings and environment configuration before running the service. Use environment variables for deployment-specific values such as the database URL, CORS origins, artifact paths, and ANSYS bridge settings. Do not commit credentials or private environment files.

For local development, the application is configured to initialize its database tables on startup. For a migration-managed database, run:

```bash
alembic upgrade head
```

Run this command from the `backend` directory.

### 4. Start the backend

From the `backend` directory, with the virtual environment activated:

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend endpoints:

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 5. Set up and start the frontend

Open a second terminal at the repository root:

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Start the development server:

```bash
npm run dev -- --port 4002
```

Open http://localhost:4002.

The frontend API client reads `NEXT_PUBLIC_API_URL`; set it to the reachable backend URL for your environment.

## ML + SMA workflow

The backend exposes a dedicated ML/SMA route group under `/api/ml`. The current route module includes:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/ml/health` | Check the ML/SMA service |
| POST | `/api/ml/dataset/generate` | Generate a dataset |
| GET | `/api/ml/dataset/stats` | Read dataset statistics |
| POST | `/api/ml/train` | Train the available models |
| GET | `/api/ml/status` | Check training/model status |
| GET | `/api/ml/models` | List available models |
| GET | `/api/ml/metrics` | Read training metrics |
| POST | `/api/ml/predict` | Request a prediction |
| POST | `/api/ml/optimize` | Run an optimization request |

Example: check the service:

```bash
curl http://localhost:8000/api/ml/health
```

Example: generate a dataset:

```bash
curl -X POST http://localhost:8000/api/ml/dataset/generate \
  -H "Content-Type: application/json" \
  -d '{"number_of_samples": 1500, "random_seed": 42}'
```

For request schemas and the complete set of registered API routes, use the interactive Swagger documentation at `http://localhost:8000/docs`.

## Testing and development checks

Run backend tests from the `backend` directory:

```bash
python -m pytest tests/ -v
```

Run frontend checks from the `frontend` directory:

```bash
npx tsc --noEmit
npm run lint
npm run build
```

## Simulation and engineering integrations

AeroMorphNet is designed to support workflows that can connect analytical models and surrogate predictions with external simulation tools. Availability depends on local installation and configuration.

- **ANSYS Fluent / Mechanical:** Requires an appropriate licensed installation and configured integration/bridge.
- **XFOIL and SU2:** Optional external tools; install and configure separately before using them.
- **Synthetic or analytical workflows:** Useful for development and interface testing, but not a substitute for validated solver or experimental data.

## Scientific validation and limitations

Engineering results must be interpreted according to their provenance and validation level.

- **Synthetic data** is generated for development and model experimentation; it is not experimental evidence.
- **Surrogate predictions** approximate relationships learned from the training dataset and may not generalize outside its coverage.
- **Analytical SMA estimates** use simplified assumptions and should not be treated as a complete constitutive material model.
- **Airfoil geometry** should be checked for geometric validity before CFD or structural analysis.
- **CFD / FEA results** should be associated with the solver, settings, mesh, boundary conditions, and validation evidence used to obtain them.
- **Experimental validation** is required before using predictions to justify real-world design or safety decisions.

Do not present synthetic, surrogate, or unverified simulation outputs as measured or experimentally validated results.

## Deployment

The frontend can be deployed to a Next.js-compatible hosting platform such as Vercel. The FastAPI backend can be deployed to a Python web-service host such as Render or to a suitable container platform.

For production:

1. Set `NEXT_PUBLIC_API_URL` to the public backend API URL.
2. Configure the backend database, preferably using a managed PostgreSQL service where appropriate.
3. Set CORS origins to the deployed frontend domain.
4. Configure solver integrations and file storage only where they are actually available.
5. Keep secrets in the hosting provider's environment-variable settings, never in source control.

## Contributing

1. Create a feature branch: `git checkout -b feature/your-change`.
2. Make a focused change and add or update tests where appropriate.
3. Run the relevant checks.
4. Commit with a clear message.
5. Push the branch and open a pull request.

## References

- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [Next.js documentation](https://nextjs.org/docs)
- [React documentation](https://react.dev/)
- [PyTorch documentation](https://pytorch.org/docs/)
- [scikit-learn documentation](https://scikit-learn.org/stable/)
- [ANSYS documentation](https://www.ansys.com/)

## Project links

- **Repository:** https://github.com/Keerrthanahey/AeroMorphNet
- **Issues:** https://github.com/Keerrthanahey/AeroMorphNet/issues

---

**AeroMorphNet — Intelligence for Adaptive Wings.**
