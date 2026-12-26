# AccidentGuard AI — System Integration Report

**Date:** 2026-12-26  
**Status:** Integrated (Frontend ↔ FastAPI ↔ ML Engine ↔ SQLite)

## Integration Matrix
| Frontend Page | Backend Endpoint(s) | Data / ML Source |
|---|---|---|
| Dashboard (`/`) | `GET /analytics/summary`, `/analytics/trends`, `/analytics/highway` | Genuine Indian aggregated CSVs + deduplicated `ETP_4_New_Data_Accidents.csv` |
| Accident Prediction (`/predict`) | `POST /predict` | Joblib RF / XGBoost / DT + `shap.TreeExplainer` + SQLite `Predictions` |
| Hotspot Detection (`/hotspots`) | `GET /hotspots`, `POST /hotspots/detect` | DBSCAN & K-Means on highway chainage (km) |
| Interactive Map (`/map`) | `GET /cities` | 2024 Indian cities dataset + verified city center coordinates |
| City Analytics (`/cities`) | `GET /cities`, `GET /analytics/city/{city}` | 2024 cities dataset + Chennai 1998–2025 |
| Dataset Management (`/datasets`) | `POST /datasets/upload`, `GET /datasets` | `ml_engine/preprocessing/ingestion.py` & `cleaner.py` |
| Model Analytics (`/models`) | `GET /model/metrics` | `ml_engine/evaluation/model_metrics.json` |
| Prediction History (`/history`) | `GET /history` | SQLite `Predictions` table |
| Settings (`/settings`) | `GET /health` | FastAPI health check + `localStorage` |
