# AccidentGuard AI — Backend API Documentation

**Base URL:** `http://localhost:8000`  
**Database:** SQLite (`backend/accidentguard.db`) with tables `Cities`, `AccidentRecords`, `RoadSegments`, `WeatherRecords`, `HotspotClusters`, `Predictions`, `ModelMetrics`.

---

## Core Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/cities` | List 50+ Indian cities with 2023–2024 accident stats |
| `POST` | `/predict` | Predict severity (RF/XGBoost/DT) + SHAP factors + segment relative risk |
| `POST` | `/predict/batch` | Batch prediction (up to 100 records) |
| `GET` | `/history` | Retrieve saved prediction history from SQLite |
| `GET` | `/model/metrics` | Retrieve genuine evaluation metrics & SHAP feature importance |
| `GET` | `/hotspots` | Retrieve DBSCAN & K-Means chainage hotspot clusters |
| `POST` | `/hotspots/detect` | Re-run DBSCAN & K-Means with custom parameters |
| `GET` | `/analytics/summary` | Overall dataset summary KPIs |
| `GET` | `/analytics/trends` | Chennai, Tamil Nadu, Top Cities, States, Collision Types |
| `GET` | `/analytics/city/{city}` | City-specific 2024 stats (& Chennai historical trend) |
| `GET` | `/analytics/highway` | Highway hourly, daily, monthly, severity & chainage stats |
| `POST` | `/datasets/upload` | Upload & preprocess CSV/Excel dataset |
| `GET` | `/datasets` | List uploaded datasets |

---

## Example: `POST /predict`
```json
{
  "model_name": "random_forest",
  "day_of_week": 7,
  "chainage_km": 496.5,
  "hour": 22,
  "month": 6,
  "multi_vehicle": 1
}
```
