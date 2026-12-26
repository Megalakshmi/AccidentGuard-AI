from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

# India approximate geographic bounding box
INDIA_LAT_MIN, INDIA_LAT_MAX = 6.0, 38.0
INDIA_LON_MIN, INDIA_LON_MAX = 68.0, 98.0

CANONICAL_COLUMNS = [
    "accident_id",
    "city",
    "state",
    "latitude",
    "longitude",
    "accident_date",
    "accident_time",
    "road_type",
    "junction_type",
    "weather",
    "road_condition",
    "lighting_condition",
    "vehicles_involved",
    "accident_severity",
]

COLUMN_ALIASES: dict[str, list[str]] = {
    "accident_id": ["accident_id", "id", "case_id", "fir_no", "record_id"],
    "city": ["city", "city_name", "town", "district", "million_plus_city"],
    "state": ["state", "state_ut", "state_name", "ut"],
    "latitude": ["latitude", "lat", "y_coord", "lat_deg"],
    "longitude": ["longitude", "lon", "lng", "long", "x_coord", "lon_deg"],
    "accident_date": ["accident_date", "date", "incident_date", "crash_date", "year"],
    "accident_time": ["accident_time", "time", "incident_time", "crash_time"],
    "road_type": ["road_type", "road_category", "highway_type", "road_class"],
    "junction_type": ["junction_type", "junction", "intersection_type"],
    "weather": ["weather", "weather_condition", "weather_conditions"],
    "road_condition": ["road_condition", "surface_condition", "road_surface"],
    "lighting_condition": ["lighting_condition", "light_condition", "lighting"],
    "vehicles_involved": ["vehicles_involved", "num_vehicles", "vehicle_count"],
    "accident_severity": ["accident_severity", "severity", "injury_severity"],
}


def map_columns(columns: list[str]) -> dict[str, str]:
    """Map raw column names to canonical AccidentGuard AI column names."""
    mapping: dict[str, str] = {}
    used_canonical: set[str] = set()
    for col in columns:
        normalized = str(col).strip().lower().replace(" ", "_").replace("-", "_")
        matched = None
        for canonical, aliases in COLUMN_ALIASES.items():
            if normalized in aliases and canonical not in used_canonical:
                matched = canonical
                used_canonical.add(canonical)
                break
        mapping[str(col)] = matched if matched else normalized
    return mapping


def read_dataset_file(file_path: Path) -> pd.DataFrame:
    """Read CSV or Excel file into a DataFrame with validation."""
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file_path)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(file_path)
    raise ValueError(f"Unsupported file format: {suffix}. Only .csv, .xlsx, and .xls are supported.")


def validate_dataframe(df: pd.DataFrame, column_mapping: dict[str, str] | None = None) -> dict[str, Any]:
    """Generate a comprehensive validation report for a DataFrame."""
    total_records = int(len(df))
    if total_records == 0:
        return {
            "total_records": 0,
            "valid_records": 0,
            "missing_values": {},
            "duplicate_records": 0,
            "invalid_coordinates": 0,
            "available_cities": [],
            "available_years": [],
            "available_features": list(df.columns),
            "column_mapping": column_mapping or {},
            "warnings": ["Dataset is empty (0 records)."],
        }

    mapped_df = df.rename(columns=column_mapping) if column_mapping else df.copy()

    missing_values: dict[str, dict[str, Any]] = {}
    for col in mapped_df.columns:
        null_count = int(mapped_df[col].isna().sum())
        if null_count > 0:
            missing_values[str(col)] = {
                "count": null_count,
                "percentage": round((null_count / total_records) * 100, 2),
            }

    duplicate_records = int(mapped_df.duplicated().sum())

    invalid_coordinates = 0
    if "latitude" in mapped_df.columns and "longitude" in mapped_df.columns:
        lat = pd.to_numeric(mapped_df["latitude"], errors="coerce")
        lon = pd.to_numeric(mapped_df["longitude"], errors="coerce")
        valid_coord_mask = (
            lat.notna()
            & lon.notna()
            & (lat >= INDIA_LAT_MIN)
            & (lat <= INDIA_LAT_MAX)
            & (lon >= INDIA_LON_MIN)
            & (lon <= INDIA_LON_MAX)
        )
        invalid_coordinates = int((~valid_coord_mask).sum())

    available_cities: list[str] = []
    if "city" in mapped_df.columns:
        available_cities = sorted(
            {str(c).strip() for c in mapped_df["city"].dropna().unique() if str(c).strip()}
        )

    available_years: list[int] = []
    if "accident_date" in mapped_df.columns:
        parsed_dates = pd.to_datetime(mapped_df["accident_date"], errors="coerce")
        years = parsed_dates.dt.year.dropna().astype(int).unique().tolist()
        if not years:
            # Handle integer year column mapped to accident_date
            numeric_years = pd.to_numeric(mapped_df["accident_date"], errors="coerce").dropna()
            years = [int(y) for y in numeric_years.unique() if 1990 <= y <= 2100]
        available_years = sorted(set(years))

    valid_records = max(0, total_records - duplicate_records - invalid_coordinates)
    warnings: list[str] = []
    if "latitude" not in mapped_df.columns or "longitude" not in mapped_df.columns:
        warnings.append("Latitude/Longitude columns not found; geospatial hotspot detection requires coordinates.")
    if "city" not in mapped_df.columns:
        warnings.append("City column not found.")

    return {
        "total_records": total_records,
        "valid_records": valid_records,
        "missing_values": missing_values,
        "duplicate_records": duplicate_records,
        "invalid_coordinates": invalid_coordinates,
        "available_cities": available_cities,
        "available_years": available_years,
        "available_features": [str(c) for c in mapped_df.columns],
        "column_mapping": column_mapping or {},
        "warnings": warnings,
    }


def ingest_dataset_file(
    raw_file_path: Path,
    processed_dir: Path,
    original_filename: str,
) -> dict[str, Any]:
    """Read, validate, clean, and store metadata for an uploaded dataset."""
    from .cleaner import clean_dataframe

    df = read_dataset_file(raw_file_path)
    col_map = map_columns([str(c) for c in df.columns])
    validation_report = validate_dataframe(df, col_map)

    cleaned_df, preprocessing_report = clean_dataframe(df, col_map)

    processed_dir.mkdir(parents=True, exist_ok=True)
    processed_filename = f"cleaned_{raw_file_path.stem}.csv"
    processed_path = processed_dir / processed_filename
    cleaned_df.to_csv(processed_path, index=False)

    metadata = {
        "dataset_id": raw_file_path.stem,
        "original_filename": original_filename,
        "raw_path": str(raw_file_path),
        "processed_path": str(processed_path),
        "file_size_bytes": raw_file_path.stat().st_size,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "validation": validation_report,
        "preprocessing": preprocessing_report,
    }

    meta_path = processed_dir / f"{raw_file_path.stem}_meta.json"
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata
