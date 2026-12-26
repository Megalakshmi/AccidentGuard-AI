# AccidentGuard AI — Highway Dataset Audit (`ETP_4_New_Data_Accidents.csv`)

**File Path:** `ml_engine/data/raw/ETP_4_New_Data_Accidents.csv`  
**File Size:** 345,984 bytes  
**Audit Script:** `scripts/audit_highway_dataset.py`

---

## 1. Dataset Overview
- **Total Records:** 8,116
- **Total Columns:** 13
- **Duplicate Records:** 4,063 exact duplicate rows
- **Missing Values:** Only `Vehicle_Type_Involved_J_V2` has missing values (6,154 rows / 75.83%, expected for single-vehicle crashes). All other 12 columns have 0 missing values.

### Columns & Data Types
| # | Column Name | Dtype | Description |
|---|---|---|---|
| 1 | `Date` | `str` | Accident date (e.g., `1/9/2013`) |
| 2 | `Day_of_Week` | `int64` | Coded day of week (1–7) |
| 3 | `Time_of_Accident` | `str` | Accident time (e.g., `13:00`) |
| 4 | `Accident_Location_A` | `int64` | Coded location type |
| 5 | `Accident_Location_A_Chainage_km` | `float64` | Highway chainage in km (e.g., `187.6`) |
| 6 | `Accident_Location_A_Chainage_km_RoadSide` | `int64` | Coded roadside / direction |
| 7 | `Accident_Severity_C` | `int64` | Coded accident severity |
| 8 | `Causes_D` | `int64` | Coded primary cause |
| 9 | `Road_Feature_E` | `int64` | Coded road feature |
| 10 | `Road_Condition_F` | `int64` | Coded road condition |
| 11 | `Weather_Conditions_H` | `int64` | Coded weather condition |
| 12 | `Vehicle_Type_Involved_J_V1` | `int64` | Coded primary vehicle type |
| 13 | `Vehicle_Type_Involved_J_V2` | `float64` | Coded secondary vehicle type (nullable) |

---

## 2. Geographical & Highway Filtering Check
- **Latitude / Longitude Columns:** **No** (`has_latitude: false`, `has_longitude: false`).
- **Road Names / Highway Sections:** **No** text column for road name or highway section.
- **Chainage Fields:** **Yes** — `Accident_Location_A_Chainage_km` and `Accident_Location_A_Chainage_km_RoadSide`.
- **Chengapally–Walayar Filtering:** **Cannot be filtered directly** from this file because there are no text columns containing `"Chengapally"` or `"Walayar"` (all location/road fields are numeric codes, and no highway name or GPS coordinates are present).

---

## 3. Suitability Assessment

| Capability | Supported? | Reason |
|---|---|---|
| **GPS-based accident hotspot detection** | **No** | No `latitude` or `longitude` columns exist. |
| **Road-segment / chainage-based hotspot detection** | **Yes** | `Accident_Location_A_Chainage_km` enables 1D chainage-based hotspot/cluster detection along the highway corridor. |
| **Accident severity classification** | **Yes** | `Accident_Severity_C` provides crash-level severity labels alongside road, weather, cause, time, and vehicle features. |
| **Accident risk prediction** | **Yes (relative/segment-level)** | Crash-level features (`Day_of_Week`, `Time_of_Accident`, `Accident_Location_A_Chainage_km`, `Road_Feature_E`, `Road_Condition_F`, `Weather_Conditions_H`, `Vehicle_Type_Involved_J_V1`) support ML risk/severity modeling after deduplication. |

---

## 4. Dataset Limitations
1. **No GPS Coordinates:** Cannot be plotted on a Leaflet map without an external chainage-to-GPS reference table.
2. **High Duplicate Rate:** 4,063 of 8,116 rows (50.06%) are exact duplicates and must be deduplicated before ML training.
3. **Integer-Coded Categories:** Columns such as `Accident_Severity_C`, `Causes_D`, `Road_Feature_E`, `Road_Condition_F`, `Weather_Conditions_H`, and `Vehicle_Type_Involved_J_V1` use numeric codes without an embedded data dictionary in the CSV.
