# AccidentGuard AI — Feature Engineering Report

**Generated:** 2026-12-24  
**Source Script:** `ml_engine/preprocessing/features.py`  
**Output Dataset:** `ml_engine/data/processed/highway_features.csv` (4,053 unique records × 22 columns)

---

## Engineered Features (From Actual Available Columns)

| Feature | Source Column(s) | Description |
|---|---|---|
| `year` | `Date` | Extracted 4-digit year |
| `month` | `Date` | Extracted month (1–12) |
| `hour` | `Time_of_Accident` | Extracted hour of day (0–23) |
| `is_night` | `hour` | Binary flag: `1` if `hour >= 20` or `hour < 6`, else `0` |
| `is_peak_hour` | `hour` | Binary flag: `1` if `hour` in `[7..10]` or `[17..20]`, else `0` |
| `is_weekend` | `Day_of_Week` | Binary flag: `1` if `Day_of_Week` in `[1, 7]`, else `0` |
| `chainage_bin_5km` | `Accident_Location_A_Chainage_km` | 5 km highway section bucket (`(chainage // 5) * 5`) |
| `segment_accident_count` | `chainage_bin_5km` | Historical crash count within the 5 km section |
| `multi_vehicle` | `Vehicle_Type_Involved_J_V2` | Binary flag: `1` if a second vehicle is recorded, else `0` |

## Constraints Respected
- No fabricated columns or synthetic GPS coordinates were added.
- Original `ETP_4_New_Data_Accidents.csv` was not modified.
