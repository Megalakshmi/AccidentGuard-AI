# AccidentGuard AI — Exploratory Data Analysis (EDA) Report

**Generated:** 2026-12-24  
**Source Script:** `ml_engine/preprocessing/eda.py`  
**Output Summary:** `ml_engine/data/processed/eda_summary.json`

---

## 1. Aggregated Indian Datasets (Kept Separate)

1. **Chennai Road Crashes (1998–2025):**
   - 28 yearly records.
   - Provides yearly counts for `Fatal Accidents`, `Fatal Killed`, `Grievous Injury`, `Minor Injury`, `Non Injury`, and `Total Accidents`.
2. **Tamil Nadu Road Crashes (1993–2025):**
   - 33 yearly records.
   - Provides state-level yearly severity counts, `Persons_Killed`, and `Persons_Injured`.
3. **India State-wise Road Accidents (2020–2024):**
   - Covers Indian States/UTs with yearly accident totals and rankings.
4. **India Large Cities Road Accidents (2023–2024):**
   - Covers 50+ million-plus cities with `Accidents`, `Killed`, `Injured`, and city rankings.
5. **India Road Accidents by Collision Type (2023–2024):**
   - Breaks down accidents, fatalities, and injuries by collision type.

---

## 2. Highway Crash-Level Dataset (`ETP_4_New_Data_Accidents.csv`)

- **Raw Records:** 8,116
- **Exact Duplicates Removed:** 4,063
- **Unique Crash Records:** 4,053
- **Geographical Granularity:** Chainage-based (`Accident_Location_A_Chainage_km`), **no GPS coordinates** (`latitude`/`longitude` absent).
- **Temporal & Environmental Analysis:**
  - Hourly distribution extracted from `Time_of_Accident` (`00`–`23`).
  - Daily distribution from `Day_of_Week` (`1`–`7`).
  - Monthly distribution extracted from `Date`.
  - Severity distribution from `Accident_Severity_C`.
  - Road-section concentrations computed in 5 km chainage bins (`chainage_bin_5km`).
