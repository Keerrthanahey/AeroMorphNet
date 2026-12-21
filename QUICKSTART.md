# AeroMorphNet Quick Start Guide

## One-Command Setup (Windows PowerShell)

```powershell
# Step 1: Clone and enter directory
git clone https://github.com/Keerrthanahey/AeroMorphNet.git
cd AeroMorphNet

# Step 2: Setup backend (Terminal 1)
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python setup_ml.py
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Step 3: Setup frontend (Terminal 2, from root)
cd frontend
npm install
npm run dev -- --port 4002
```

## Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:4002 | Web UI |
| Backend API | http://localhost:8000 | REST endpoints |
| API Docs | http://localhost:8000/docs | Swagger UI |
| ReDoc | http://localhost:8000/redoc | Alternative docs |

## Key API Examples

### Generate Airfoil
```bash
curl -X POST http://localhost:8000/api/v1/airfoils/generate \
  -H "Content-Type: application/json" \
  -d '{"method": "naca", "code": "2411"}'
```

### Get Prediction
```bash
curl -X POST http://localhost:8000/api/v1/predictions \
  -H "Content-Type: application/json" \
  -d '{
    "AoA": 5, "velocity": 10, "Re": 100000,
    "thickness_tc": 0.12, "num_actuators": 2,
    "sma_activation": 0.5
  }'
```

### List Models
```bash
curl http://localhost:8000/api/v1/models
```

### Check Simulator Status
```bash
curl http://localhost:8000/api/v1/simulations/adapters
```

## What's Ready Now

✅ **Backend**: 
- FastAPI running on port 8000
- All core API routes implemented
- Database with Alembic migrations
- PyTorch model trained on synthetic data
- 40+ endpoints across 12 modules

✅ **Frontend**: 
- Next.js running on port 4002
- Landing page with hero, stats, features
- All workspace routes created
- Tailwind CSS and Framer Motion configured
- Ready for data binding

✅ **ML Pipeline**: 
- Synthetic dataset generator (500 samples)
- PyTorch multi-input/output model
- Training, validation, test split
- Model serialization and loading
- Inference service with preprocessing

✅ **Documentation**:
- Comprehensive README
- Implementation report
- This quick-start guide

## What Needs Frontend Work

These workspace pages have routes but need data binding:
- `/dashboard` - Connect to API stats
- `/airfoil` - Interactive geometry editor
- `/sma` - Configuration form
- `/predictions` - Inference interface
- `/optimization` - PSO visualization
- `/digital-twin` - 3D wing rendering
- `/models` - Model registry display
- `/datasets` - Dataset import/preview
- `/research` - Experiment history

Each is a straightforward form submission + API call + result display.

## Git Commit Info

Latest commit: `a8c4018`

```
feat: implement complete AeroMorphNet full-stack platform
- 86 files changed, 5608 insertions
- Backend API complete with 40+ endpoints
- ML pipeline with training and inference
- Database migrations applied
- Frontend structure ready for integration
```

## Next Steps

### To Test Everything Works
```bash
# Backend health check
curl http://localhost:8000/api/health

# Frontend renders
# Navigate to http://localhost:4002
```

### To Train Your Own Model
```python
# From backend directory
from app.ml.training.trainer import train_model, TrainingConfig
from app.ml.data.dataset import generate_synthetic_aerodynamic_dataset, save_dataset

# Generate data
df = generate_synthetic_aerodynamic_dataset(n_samples=1000)
save_dataset(df, Path("data/processed/my_dataset.parquet"))

# Train
config = TrainingConfig(epochs=100, batch_size=16)
results = train_model(
    dataset_path="data/processed/my_dataset.parquet",
    output_dir="artifacts/models/my_model_v1",
    config=config
)
```

### To Deploy to Vercel
```bash
vercel deploy --prod
# Remember to set: NEXT_PUBLIC_API_BASE_URL environment variable
```

### To Deploy Backend
- Push to GitHub
- Connect to Render.com, Railway, or AWS
- Set DATABASE_URL to PostgreSQL
- Deploy with `python -m uvicorn app.main:app`

## Scientific Responsibility

- All synthetic data is labeled as such
- Model predictions include data source provenance
- No fabricated solver results or experimental data
- Assumptions clearly documented
- All code properly type-hinted

## Support

- **Docs**: See README.md and FINAL_REPORT.md
- **Issues**: github.com/Keerrthanahey/AeroMorphNet/issues
- **API Swagger**: http://localhost:8000/docs

---

**Current Status**: Alpha - Core systems complete, frontend workspaces ready for data integration
**Commit**: a8c4018 - Complete full-stack platform implementation
**Ready for**: Development, testing, customization, and deployment
