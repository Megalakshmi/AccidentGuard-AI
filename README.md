# AccidentGuard AI

Intelligent Road Accident Risk Prediction and Hotspot Detection System for India.

## Problem Statement
Road traffic accidents in India cause significant fatalities and injuries annually. AccidentGuard AI provides an end-to-end analytics, chainage-based hotspot detection, and explainable ML severity classification platform built on genuine Indian datasets.

## Features
- **Executive Dashboard:** Aggregated city/state/collision-type trends and highway crash-level analytics.
- **Accident Severity & Segment Risk Prediction:** Random Forest, XGBoost, and Decision Tree models with **SHAP** local explanations and historical 5 km segment relative risk scores.
- **Chainage-Based Hotspot Detection:** **DBSCAN** and **K-Means** clustering on highway chainage (km) without fabricating GPS coordinates.
- **Interactive India Map:** Leaflet visualization of major Indian cities using verified city-level 2024 statistics.
- **Dataset Management:** CSV/Excel upload, column alias mapping, validation reports, and automated cleaning.
- **Prediction History:** SQLite-persisted predictions with search, filtering, and pagination.

## Architecture
- **Frontend (`frontend/`):** React 18, Vite, Tailwind CSS v4, React Router, Axios, Recharts, Leaflet, Lucide React.
- **Backend (`backend/`):** Python 3.12, FastAPI, Pydantic, SQLAlchemy, SQLite (`accidentguard.db`).
- **ML Engine (`ml_engine/`):** Scikit-learn, XGBoost, Pandas, NumPy, Joblib, SHAP.

## Genuine Dataset Sources
- `chennai-road-crashes-1998-2025.csv`
- `tn-road-crashes-1993-2025.csv`
- `road-accidents-2024-states-road-accidents.csv`
- `road-accidents-2024-cities-accidents-fatalities.csv`
- `road-accidents-2024-type-of-collision.csv`
- `ETP_4_New_Data_Accidents.csv` (deduplicated from 8,116 to 4,053 unique highway crash records)

## Local Execution (Windows)
```powershell
# 1. Start Backend
cd "d:\accident guard\AccidentGuard-AI\backend"
..\.venv\Scripts\uvicorn.exe main:app --reload --host 0.0.0.0 --port 8000

# 2. Start Frontend (in a new terminal)
cd "d:\accident guard\AccidentGuard-AI\frontend"
npm run dev
```

## Documentation
- [Backend API Documentation](docs/backend_api_documentation.md)
- [Dataset Audit Report](docs/dataset_audit_report.md)
- [Highway Dataset Audit](docs/highway_dataset_audit.md)
- [ML Training Report](docs/ml_training_report.md)
- [Hotspot Detection Report](docs/hotspot_detection_report.md)
- [Deployment Guide](docs/deployment_guide.md)

## Known Limitations
- `ETP_4_New_Data_Accidents.csv` records highway chainage (km) rather than GPS coordinates; therefore, hotspot detection is 1D corridor-based.
- Segment risk scores represent historical crash frequency, not calibrated accident occurrence probabilities.
