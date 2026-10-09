# AeroMorphNet

**AI-Driven Aerodynamic and SMA Morphing Optimization Network**

An integrated research and engineering platform for adaptive aircraft wings using Shape Memory Alloy (SMA) actuators, parameterized airfoil geometry, AI-powered aerodynamic prediction, and multi-objective optimization.

## Features

- **Airfoil Design**: NACA 4-digit and PARSEC parameterized geometry generation with validation
- **SMA Configuration**: Shape Memory Alloy actuator placement and property configuration
- **AI/ML Prediction**: PyTorch multi-input, multi-output neural network for aerodynamic and structural prediction
- **Multi-Objective Optimization**: Particle Swarm Optimization for design optimization
- **Simulation Interface**: Synthetic demonstration adapter with provision for XFOIL, SU2, and ANSYS
- **Digital Twin**: Interactive 3D visualization of wing geometry and actuation state
- **Research Workflow**: Experiment tracking and results export

## Architecture

```
┌─────────────────────────────────────┐
│   Frontend (Next.js + React)        │
│   Port 4002                         │
└──────────┬──────────────────────────┘
           │ REST API
           ▼
┌──────────────────────────────────────┐
│   Backend (FastAPI)                 │
│   Port 8000                        │
│   ├── Airfoil Geometry              │
│   ├── SMA Engineering               │
│   ├── ML/AI Models                  │
│   ├── Optimization Engine           │
│   ├── Simulation Adapters          │
│   └── Research Database             │
└──────────┬────────────────────────────┘
           │ SQL
           ▼
      SQLite/PostgreSQL
```

## Prerequisites

### Windows PowerShell

- Node.js 20+ (LTS)
- Python 3.11 or 3.13
- Git
- PowerShell 7+ or Windows PowerShell

### Linux/macOS

- Node.js 20+ (LTS)
- Python 3.11 or 3.13
- Git
- Bash

## Installation

### Windows PowerShell Setup

```powershell
# Clone repository
git clone https://github.com/Keerrthanahey/AeroMorphNet.git
cd AeroMorphNet

# Backend setup
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Generate database and train initial model
python setup_ml.py

# Frontend setup (open new PowerShell window)
cd frontend
npm install
```

### Linux/macOS Setup

```bash
# Clone repository
git clone https://github.com/Keerrthanahey/AeroMorphNet.git
cd AeroMorphNet

# Backend setup
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Generate database and train initial model
python setup_ml.py

# Frontend setup (open new terminal)
cd frontend
npm install
```

## Running Locally

### Start Backend

```powershell
# PowerShell - from backend directory
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Access API: `http://localhost:8000`  
Swagger UI: `http://localhost:8000/docs`

### Start Frontend

```powershell
# PowerShell - from frontend directory
npm run dev -- --port 4002
```

Access: `http://localhost:4002`

### Configuration

#### Backend `.env` (already provided)

```
APP_NAME=AeroMorphNet API
APP_ENV=development
DEBUG=true
DATABASE_URL=sqlite:///./aeromorphnet.db
CORS_ORIGINS=http://localhost:4002,http://localhost:3000
ANSYS_BRIDGE_ENABLED=false
```

#### Frontend Environment

Create `frontend/.env.local`:

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Usage Workflow

### 1. Generate Airfoil Geometry

```bash
POST http://localhost:8000/api/v1/airfoils/generate
{
  "method": "naca",
  "code": "2411"
}
```

### 2. Configure SMA Actuator

```bash
POST http://localhost:8000/api/v1/sma/configurations
{
  "num_actuators": 2,
  "activation_temp": 70,
  "displacement_mm": 2.0
}
```

### 3. Get AI Prediction

```bash
POST http://localhost:8000/api/v1/predictions
{
  "AoA": 5.0,
  "velocity": 10.0,
  "Re": 100000,
  "Mach": 0.1,
  "density": 1.225,
  "thickness_tc": 0.12,
  "camber_mc": 0.04,
  "x_crest_upper": 0.4,
  "x_crest_lower": 0.4,
  "num_actuators": 2,
  "sma_activation": 0.5,
  "sma_displacement": 1.5
}
```

### 4. Run Optimization

```bash
POST http://localhost:8000/api/v1/optimization/jobs
{
  "objective": "maximize_LD",
  "n_iterations": 50,
  "swarm_size": 20
}
```

### 5. Execute Simulation

```bash
POST http://localhost:8000/api/v1/simulations/jobs
{
  "adapter": "synthetic",
  "design_config": {}
}
```

## Database

### Initialize Migrations

```bash
# From backend directory
alembic upgrade head
```

### Create New Migration

```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Model Training

### Generate Synthetic Dataset

```python
from app.ml.data.dataset import generate_synthetic_aerodynamic_dataset

df = generate_synthetic_aerodynamic_dataset(n_samples=500)
```

### Train Model

```python
from app.ml.training.trainer import train_model, TrainingConfig

config = TrainingConfig(epochs=50, batch_size=32)
results = train_model(
    dataset_path="data/processed/synthetic_aerodynamic_v1.parquet",
    output_dir="artifacts/models/aeromorphnet_v1",
    config=config
)
```

### Use Pre-trained Model

Models are automatically loaded from `artifacts/models/aeromorphnet_v1/` on first prediction request.

## Docker Compose (Optional)

```yaml
# docker-compose.yml provided for PostgreSQL development
docker compose up
```

## Testing

### Backend Tests

```bash
# From backend directory
python -m pytest tests/ -v
```

### Frontend Type Checking

```bash
# From frontend directory
npx tsc --noEmit
npm run lint
npm run build
```

## Scientific Assumptions & Limitations

### Data Provenance

- **SYNTHETIC**: Analytically generated data using documented approximations
- **SURROGATE**: Predictions from the trained ML model
- **EXPERIMENTAL**: From physical testing (not yet available)
- **SOLVER**: From external CFD/FEA solvers

### Model Validation

- The trained AeroMorphNet model uses a synthetic dataset for development/demonstration
- Model predictions on synthetic data should NOT be treated as validated aerodynamic results
- All model predictions must be marked with dataset source and should be validated against experimental or high-fidelity CFD data before use in design decisions

### External Solvers

- **XFOIL**: Optional, requires separate installation
- **SU2**: Optional, requires separate installation  
- **ANSYS Fluent/Mechanical**: Optional, requires licensed software
- Synthetic adapter always available for demonstration

### Airfoil Geometry

- NACA generation uses standard 4-digit formulation
- PARSEC implementation is approximate and simplified
- Geometries should be validated in CAD/CFD before structural analysis

### SMA Modeling

- Actuator estimates are simplified analytical approximations
- Full constitutive material modeling not implemented
- Pre-strain, hysteresis, and temperature dynamics are approximated

## Deployment

### Vercel (Frontend)

```bash
# Configure in vercel.json
# Set NEXT_PUBLIC_API_BASE_URL to production backend URL
vercel deploy
```

### Backend Deployment

Suitable hosting for FastAPI:
- Render.com
- Railway
- AWS Elastic Beanstalk
- Docker on any VPS

### Environment Variables for Production

```
APP_ENV=production
DATABASE_URL=postgresql://...
CORS_ORIGINS=https://yourdomain.com
```

## API Documentation

After starting the backend, navigate to:

`http://localhost:8000/docs` - Swagger UI  
`http://localhost:8000/redoc` - ReDoc

## Troubleshooting

### Port Already in Use

```bash
# Find and kill process on port 8000 (Linux/macOS)
lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Model Not Loading

Ensure `artifacts/models/aeromorphnet_v1/` exists and contains:
- `model.pt` - PyTorch model checkpoint
- `metadata.json` - Training metadata
- `scaler.json` - Feature scalers

Run `python setup_ml.py` to generate these.

### Database Errors

```bash
# Reset SQLite database
rm aeromorphnet.db
python -m uvicorn app.main:app --port 8000
```

## Project Structure

```
AeroMorphNet/
├── frontend/                 # Next.js application
│   ├── src/
│   │   ├── app/            # Page routes
│   │   ├── components/     # React components
│   │   ├── services/       # API client
│   │   └── types/          # TypeScript definitions
│   └── package.json
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── main.py        # FastAPI app
│   │   ├── models.py      # SQLAlchemy ORM
│   │   ├── api/           # Route modules
│   │   ├── services/      # Business logic
│   │   ├── ml/            # ML/AI pipeline
│   │   │   ├── data/      # Dataset utilities
│   │   │   ├── models/    # NN architectures
│   │   │   ├── training/  # Training pipeline
│   │   │   └── inference/ # Prediction service
│   │   └── ...
│   ├── tests/
│   ├── alembic/           # Database migrations
│   ├── setup_ml.py        # Initial setup
│   └── requirements.txt
├── data/                   # Datasets
├── artifacts/              # Model checkpoints
└── README.md
```

## Contributing

1. Create a feature branch: `git checkout -b feature/xyz`
2. Make changes preserving working code
3. Add tests
4. Commit: `git commit -m "feat: xyz"`
5. Push: `git push origin feature/xyz`
6. Create Pull Request

## References

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Next.js Docs](https://nextjs.org/docs)
- [PyTorch Docs](https://pytorch.org/docs/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [Alembic Docs](https://alembic.sqlalchemy.org/)

## License

MIT License - See LICENSE file

## Support

For issues or questions:
- GitHub Issues: https://github.com/Keerrthanahey/AeroMorphNet/issues
- Discussions: https://github.com/Keerrthanahey/AeroMorphNet/discussions

---

**Status**: Alpha - Development and testing in progress  
**Last Updated**: 2025  
**Maintained by**: AeroMorphNet Research Team
