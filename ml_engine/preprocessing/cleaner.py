from __future__ import annotations

from typing import Any

import pandas as pd

from .ingestion import INDIA_LAT_MAX, INDIA_LAT_MIN, INDIA_LON_MAX, INDIA_LON_MIN

CITY_STANDARDIZATION_MAP = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "madras": "Chennai",
    "chennai": "Chennai",
    "new delhi": "Delhi",
    "delhi": "Delhi",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "hyderabad": "Hyderabad",
    "calcutta": "Kolkata",
    "kolkata": "Kolkata",
    "poona": "Pune",
    "pune": "Pune",
    "ahmedabad": "Ahmedabad",
    "jaipur": "Jaipur",
    "cochin": "Kochi",
    "kochi": "Kochi",
}


def standardize_city_name(value: Any) -> Any:
    if pd.isna(value):
        return value
    cleaned = str(value).strip()
    if not cleaned:
        return pd.NA
    return CITY_STANDARDIZATION_MAP.get(cleaned.lower(), cleaned.title())


def clean_dataframe(
    df: pd.DataFrame, column_mapping: dict[str, str]
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean and standardize an accident DataFrame while documenting all changes."""
    actions_log: list[str] = []
    initial_rows = int(len(df))

    cleaned = df.rename(columns=column_mapping).copy()
    actions_log.append("Standardized column names using flexible alias mapping.")

    if initial_rows == 0:
        return cleaned, {
            "status": "completed_empty",
            "initial_records": 0,
            "final_records": 0,
            "duplicates_removed": 0,
            "invalid_coordinates_removed": 0,
            "outliers_flagged": 0,
            "actions_log": actions_log,
        }

    # Remove exact duplicates
    before_dedup = len(cleaned)
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    duplicates_removed = int(before_dedup - len(cleaned))
    if duplicates_removed > 0:
        actions_log.append(f"Removed {duplicates_removed} exact duplicate records.")

    # Standardize city names
    if "city" in cleaned.columns:
        cleaned["city"] = cleaned["city"].apply(standardize_city_name)
        actions_log.append("Standardized city names (e.g., Bangalore -> Bengaluru, Madras -> Chennai).")

    # Convert & validate coordinates
    invalid_coords_removed = 0
    if "latitude" in cleaned.columns and "longitude" in cleaned.columns:
        cleaned["latitude"] = pd.to_numeric(cleaned["latitude"], errors="coerce")
        cleaned["longitude"] = pd.to_numeric(cleaned["longitude"], errors="coerce")
        valid_mask = (
            cleaned["latitude"].notna()
            & cleaned["longitude"].notna()
            & (cleaned["latitude"] >= INDIA_LAT_MIN)
            & (cleaned["latitude"] <= INDIA_LAT_MAX)
            & (cleaned["longitude"] >= INDIA_LON_MIN)
            & (cleaned["longitude"] <= INDIA_LON_MAX)
        )
        invalid_coords_removed = int((~valid_mask).sum())
        if invalid_coords_removed > 0:
            cleaned = cleaned[valid_mask].reset_index(drop=True)
            actions_log.append(
                f"Removed {invalid_coords_removed} records with missing or out-of-India coordinates "
                f"(valid bounds: lat [{INDIA_LAT_MIN}, {INDIA_LAT_MAX}], lon [{INDIA_LON_MIN}, {INDIA_LON_MAX}])."
            )

    # Format dates
    if "accident_date" in cleaned.columns:
        parsed_dates = pd.to_datetime(cleaned["accident_date"], errors="coerce")
        if parsed_dates.notna().any():
            cleaned["accident_date"] = parsed_dates.dt.strftime("%Y-%m-%d").fillna(
                cleaned["accident_date"].astype(str)
            )
            actions_log.append("Formatted accident_date values to ISO YYYY-MM-DD where parseable.")

    # Format times
    if "accident_time" in cleaned.columns:
        parsed_times = pd.to_datetime(cleaned["accident_time"], errors="coerce")
        if parsed_times.notna().any():
            cleaned["accident_time"] = parsed_times.dt.strftime("%H:%M:%S").fillna(
                cleaned["accident_time"].astype(str)
            )
            actions_log.append("Formatted accident_time values to HH:MM:SS where parseable.")

    # Convert vehicles_involved and identify outliers
    outliers_flagged = 0
    if "vehicles_involved" in cleaned.columns:
        cleaned["vehicles_involved"] = pd.to_numeric(
            cleaned["vehicles_involved"], errors="coerce"
        ).astype("Int64")
        outlier_mask = (cleaned["vehicles_involved"] < 0) | (cleaned["vehicles_involved"] > 20)
        outliers_flagged = int(outlier_mask.fillna(False).sum())
        if outliers_flagged > 0:
            actions_log.append(
                f"Flagged {outliers_flagged} outlier records in vehicles_involved (<0 or >20); retained for review."
            )

    return cleaned, {
        "status": "completed",
        "initial_records": initial_rows,
        "final_records": int(len(cleaned)),
        "duplicates_removed": duplicates_removed,
        "invalid_coordinates_removed": invalid_coords_removed,
        "outliers_flagged": outliers_flagged,
        "actions_log": actions_log,
    }
