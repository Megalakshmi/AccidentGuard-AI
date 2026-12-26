# AccidentGuard AI — Complete Dataset Audit & Validation Report

**Audit Date:** 2026-12-24  
**Directory Audited:** `ml_engine/data/raw/`  
**Audit Script:** `scripts/audit_datasets.py`

---

## 1. File Inspection & Separation

### Genuine Datasets (5 files)
1. `chennai-road-crashes-1998-2025.csv` (1,534 bytes, `utf-8-sig`, delimiter `,`)
2. `tn-road-crashes-1993-2025.csv` (1,831 bytes, `utf-8-sig`, delimiter `,`)
3. `road-accidents-2024-states-road-accidents.csv` (2,973 bytes, `utf-8-sig`, delimiter `,`)
4. `road-accidents-2024-cities-accidents-fatalities.csv` (3,409 bytes, `utf-8-sig`, delimiter `,`)
5. `road-accidents-2024-type-of-collision.csv` (1,333 bytes, `utf-8-sig`, delimiter `,`)

### Synthetic Test Files (Excluded from Genuine Analysis)
- `20261224_022056_150422_synthetic_test.csv` (291 bytes)
- `20261224_022057_f4006a_synthetic_minimal.csv` (44 bytes)

---

## 2. Dataset Summary & Data Quality Report

| Dataset | Rows | Cols | Duplicates | Missing Values | Years Covered | Granularity |
|---|---|---|---|---|---|---|
| `chennai-road-crashes-1998-2025.csv` | 28 | 10 | 0 | 0 | 1998–2025 | Yearly aggregate (Chennai) |
| `tn-road-crashes-1993-2025.csv` | 33 | 9 | 0 | 0 | 1993–2025 (`Year` has string footnotes/formatting in 2 rows) | Yearly aggregate (Tamil Nadu) |
| `road-accidents-2024-states-road-accidents.csv` | 39 | 14 | 0 | 39 cells across 14 cols (includes 2 footnote/blank rows) | 2020–2024 (column-wise) | State/UT aggregate (37 unique) |
| `road-accidents-2024-cities-accidents-fatalities.csv` | 51 | 14 | 0 | 7 cells (1 summary row missing `Sl No` & rankings) | 2023–2024 (column-wise) | City aggregate (51 unique incl. Total) |
| `road-accidents-2024-type-of-collision.csv` | 19 | 10 | 0 | 27 cells (`%Change-*` cols have 9 missing each) | 2023–2024 (column-wise) | Collision-type aggregate |

### Notable Data Type Observations
- Numeric counts in `road-accidents-2024-cities-accidents-fatalities.csv`, `road-accidents-2024-states-road-accidents.csv`, and `road-accidents-2024-type-of-collision.csv` are stored as `str` (likely due to comma-formatted numbers or footnote markers) and require numeric parsing during cleaning.
- `chennai-road-crashes-1998-2025.csv` has a minor column typo: `Grievous Injurty - Injured`.

---

## 3. Geographical Data Availability

| Dataset | Latitude | Longitude | Location | City | State | Road Name | Record Type |
|---|---|---|---|---|---|---|---|
| `chennai-road-crashes-1998-2025.csv` | No | No | No | Implicit (Chennai) | No | No | Aggregated |
| `tn-road-crashes-1993-2025.csv` | No | No | No | No | Implicit (Tamil Nadu) | No | Aggregated |
| `road-accidents-2024-states-road-accidents.csv` | No | No | No | No | Yes (`State`) | No | Aggregated |
| `road-accidents-2024-cities-accidents-fatalities.csv` | No | No | No | Yes (`City`) | No | No | Aggregated |
| `road-accidents-2024-type-of-collision.csv` | No | No | No | No | No | No | Aggregated |

**Key Finding:** **None** of the 5 genuine datasets contain `latitude`, `longitude`, `accident location`, or `road name`. All 5 datasets are **aggregated statistical tables**, not individual crash-level records.

---

## 4. Dataset Suitability & Combination Rules

| Use Case | Suitable? | Applicable Dataset(s) | Notes |
|---|---|---|---|
| **1. City-level accident analytics** | **Yes** | `road-accidents-2024-cities-accidents-fatalities.csv`, `chennai-road-crashes-1998-2025.csv` | Covers 50+ Indian cities (2023–2024) and Chennai long-term trends (1998–2025). |
| **2. State-level accident analytics** | **Yes** | `road-accidents-2024-states-road-accidents.csv`, `tn-road-crashes-1993-2025.csv` | Covers all Indian States/UTs (2020–2024) and Tamil Nadu long-term trends (1993–2025). |
| **3. Collision type analysis** | **Yes** | `road-accidents-2024-type-of-collision.csv` | Compares 2023 vs 2024 accidents, fatalities, and injuries by collision type. |
| **4. Accident hotspot detection (DBSCAN / K-Means)** | **No** | None currently | Requires individual crash-level `latitude` and `longitude` coordinates. |
| **5. Accident risk prediction (RF / XGBoost)** | **No (crash-level)** | None currently | Crash-level risk prediction requires individual records with road, junction, weather, and time features. |
| **6. Accident severity classification** | **No (crash-level)** | None currently | `chennai` and `tn` datasets provide yearly severity counts, not individual labelled crash records. |

### Which Datasets Can Be Combined vs. Kept Separate
- **Keep Separate:** All 5 datasets have different granularities (city-year, state-year, collision-type, Chennai time-series, Tamil Nadu time-series) and **must not** be merged into a single flat table.
- **Analytically Comparable:** `chennai-road-crashes-1998-2025.csv` (2023–2024) can be cross-referenced against the `Chennai` row in `road-accidents-2024-cities-accidents-fatalities.csv`, and `tn-road-crashes-1993-2025.csv` against `Tamil Nadu` in `road-accidents-2024-states-road-accidents.csv`.

---

## 5. Additional Data Requirements for ML & Hotspots
To unlock **Module 1 (Risk Prediction)**, **Module 2 (DBSCAN / K-Means Hotspot Detection)**, and **Module 3 (Severity Classification)** without fabricating data:
1. **Individual Crash-Level Dataset** with `latitude`, `longitude`, `accident_date`, `accident_time`, `road_type`, `junction_type`, `weather`, `road_condition`, and `accident_severity` (e.g., iRAD/e-DAR exports or open city police crash-level datasets).
2. **Supporting Geospatial & Weather Data** in `ml_engine/data/external/` (OpenStreetMap road/junction extracts and Copernicus ERA5 hourly weather).
