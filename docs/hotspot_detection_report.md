# AccidentGuard AI — Phase 5 Hotspot Detection Report

**Generated:** 2026-12-24  
**Source Script:** `ml_engine/models/hotspot_detection.py`  
**Output:** `ml_engine/evaluation/hotspot_clusters.json`

---

## 1. Methodology
- **Data:** Deduplicated `ETP_4_New_Data_Accidents.csv` (**4,053** unique records) using `Accident_Location_A_Chainage_km`.
- **Important:** This is **highway chainage-based hotspot detection (1D corridor)**, NOT GPS-based hotspot detection, because the dataset contains no `latitude` or `longitude` columns.
- **DBSCAN:** `eps = 2.0 km`, `min_samples = 25` → **7** high-density clusters detected.
- **K-Means:** `k = 6` → **6** corridor clusters detected for comparison.
- **Risk Classification:** Normalized relative risk score (`0–100`): `CRITICAL` (≥75), `HIGH` (≥50), `MODERATE` (≥25), `LOW` (<25).
