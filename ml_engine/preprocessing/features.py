from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"


def build_highway_features() -> dict[str, Any]:
    """Engineer features from deduplicated ETP_4_New_Data_Accidents.csv."""
    df = pd.read_csv(RAW_DIR / "ETP_4_New_Data_Accidents.csv", low_memory=False)
    df = df.drop_duplicates().reset_index(drop=True)

    parsed_date = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
    parsed_time = pd.to_datetime(df["Time_of_Accident"], format="%H:%M", errors="coerce")

    df["year"] = parsed_date.dt.year.fillna(0).astype(int)
    df["month"] = parsed_date.dt.month.fillna(0).astype(int)
    df["hour"] = parsed_time.dt.hour.fillna(-1).astype(int)
    df["is_night"] = ((df["hour"] >= 20) | ((df["hour"] >= 0) & (df["hour"] < 6))).astype(int)
    df["is_peak_hour"] = (df["hour"].between(7, 10) | df["hour"].between(17, 20)).astype(int)
    df["is_weekend"] = df["Day_of_Week"].isin([1, 7]).astype(int)

    df["chainage_bin_5km"] = ((df["Accident_Location_A_Chainage_km"] // 5) * 5).astype(float)
    seg_counts = df["chainage_bin_5km"].value_counts().to_dict()
    df["segment_accident_count"] = df["chainage_bin_5km"].map(seg_counts).astype(int)
    df["multi_vehicle"] = df["Vehicle_Type_Involved_J_V2"].notna().astype(int)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "highway_features.csv"
    df.to_csv(out_path, index=False)

    return {
        "output_path": str(out_path),
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "engineered_features": [
            "year",
            "month",
            "hour",
            "is_night",
            "is_peak_hour",
            "is_weekend",
            "chainage_bin_5km",
            "segment_accident_count",
            "multi_vehicle",
        ],
    }


if __name__ == "__main__":
    info = build_highway_features()
    print(info)
