from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"


def _to_num(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")


def analyze_chennai() -> dict[str, Any]:
    df = pd.read_csv(RAW_DIR / "chennai-road-crashes-1998-2025.csv", encoding="utf-8-sig")
    trends = [
        {
            "year": int(r["YEAR"]),
            "total_accidents": int(r["Total Accidents"]),
            "fatal_accidents": int(r["Fatal Accidents"]),
            "fatal_killed": int(r["Fatal Killed"]),
            "grievous_accidents": int(r["Grievous Injury - Accidents"]),
            "minor_accidents": int(r["Minor Injury - Accidents"]),
        }
        for _, r in df.iterrows()
    ]
    return {
        "rows": int(len(df)),
        "year_range": [int(df["YEAR"].min()), int(df["YEAR"].max())],
        "total_accidents_sum": int(df["Total Accidents"].sum()),
        "total_fatal_killed": int(df["Fatal Killed"].sum()),
        "trends": trends,
    }


def analyze_tamil_nadu() -> dict[str, Any]:
    df = pd.read_csv(RAW_DIR / "tn-road-crashes-1993-2025.csv", encoding="utf-8-sig")
    df["Year_Clean"] = pd.to_numeric(df["Year"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
    df = df.dropna(subset=["Year_Clean"]).copy()
    df["Year_Clean"] = df["Year_Clean"].astype(int)
    trends = [
        {
            "year": int(r["Year_Clean"]),
            "total_accidents": int(r["Total_Accidents"]),
            "fatal_accidents": int(r["Fatal_Accidents"]),
            "persons_killed": int(r["Persons_Killed"]),
            "persons_injured": int(r["Persons_Injured"]),
        }
        for _, r in df.iterrows()
    ]
    return {
        "rows": int(len(df)),
        "year_range": [int(df["Year_Clean"].min()), int(df["Year_Clean"].max())],
        "total_accidents_sum": int(df["Total_Accidents"].sum()),
        "total_persons_killed": int(df["Persons_Killed"].sum()),
        "trends": trends,
    }


def analyze_states() -> dict[str, Any]:
    df = pd.read_csv(RAW_DIR / "road-accidents-2024-states-road-accidents.csv", encoding="utf-8-sig")
    df = df.dropna(subset=["State"]).copy()
    df = df[~df["State"].astype(str).str.contains("All India|Total|#", case=False, na=False)].copy()
    df["acc_2023"] = _to_num(df["2023 Accidents"])
    df["acc_2024"] = _to_num(df["2024 Accidents"])
    df = df.dropna(subset=["acc_2024"]).sort_values("acc_2024", ascending=False)
    top_states = [
        {
            "state": str(r["State"]).strip(),
            "accidents_2023": int(r["acc_2023"]) if pd.notna(r["acc_2023"]) else 0,
            "accidents_2024": int(r["acc_2024"]),
        }
        for _, r in df.head(15).iterrows()
    ]
    return {
        "states_count": int(len(df)),
        "total_2024_accidents": int(df["acc_2024"].sum()),
        "top_states": top_states,
    }


def analyze_cities() -> dict[str, Any]:
    df = pd.read_csv(RAW_DIR / "road-accidents-2024-cities-accidents-fatalities.csv", encoding="utf-8-sig")
    df = df.dropna(subset=["City"]).copy()
    df = df[~df["City"].astype(str).str.contains("Total", case=False, na=False)].copy()
    df["acc_2023"] = _to_num(df["2023 Accidents"])
    df["acc_2024"] = _to_num(df["2024 Accidents"])
    df["killed_2024"] = _to_num(df["2024 Killed"])
    df["injured_2024"] = _to_num(df["2024 Injured"])
    df = df.dropna(subset=["acc_2024"]).sort_values("acc_2024", ascending=False)

    cities_list = [
        {
            "city": str(r["City"]).strip(),
            "accidents_2023": int(r["acc_2023"]) if pd.notna(r["acc_2023"]) else 0,
            "accidents_2024": int(r["acc_2024"]),
            "killed_2024": int(r["killed_2024"]) if pd.notna(r["killed_2024"]) else 0,
            "injured_2024": int(r["injured_2024"]) if pd.notna(r["injured_2024"]) else 0,
        }
        for _, r in df.iterrows()
    ]
    return {
        "cities_count": int(len(df)),
        "total_2024_accidents": int(df["acc_2024"].sum()),
        "total_2024_killed": int(df["killed_2024"].sum()),
        "top_cities": cities_list[:15],
        "all_cities": cities_list,
    }


def analyze_collision_types() -> dict[str, Any]:
    df = pd.read_csv(RAW_DIR / "road-accidents-2024-type-of-collision.csv", encoding="utf-8-sig")
    df = df.dropna(subset=["Type of collision"]).copy()
    df = df[~df["Type of collision"].astype(str).str.contains("Total", case=False, na=False)].copy()
    df["acc_2023"] = _to_num(df["2023-Accidents"])
    df["acc_2024"] = _to_num(df["2024-Accidents"])
    df["killed_2024"] = _to_num(df["2024-Killed"])
    df = df.dropna(subset=["acc_2024"]).sort_values("acc_2024", ascending=False)
    items = [
        {
            "collision_type": str(r["Type of collision"]).strip(),
            "accidents_2023": int(r["acc_2023"]) if pd.notna(r["acc_2023"]) else 0,
            "accidents_2024": int(r["acc_2024"]),
            "killed_2024": int(r["killed_2024"]) if pd.notna(r["killed_2024"]) else 0,
        }
        for _, r in df.iterrows()
    ]
    return {"collision_types_count": int(len(items)), "distribution": items}


def analyze_highway() -> dict[str, Any]:
    df_raw = pd.read_csv(RAW_DIR / "ETP_4_New_Data_Accidents.csv", low_memory=False)
    raw_count = int(len(df_raw))
    df = df_raw.drop_duplicates().reset_index(drop=True)
    unique_count = int(len(df))

    # Parse hour & date
    parsed_time = pd.to_datetime(df["Time_of_Accident"], format="%H:%M", errors="coerce")
    df["hour"] = parsed_time.dt.hour
    parsed_date = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
    df["month"] = parsed_date.dt.month

    hourly = [
        {"hour": int(h), "count": int(c)}
        for h, c in df["hour"].value_counts().sort_index().items()
        if pd.notna(h)
    ]
    daily = [
        {"day_of_week": int(d), "count": int(c)}
        for d, c in df["Day_of_Week"].value_counts().sort_index().items()
    ]
    monthly = [
        {"month": int(m), "count": int(c)}
        for m, c in df["month"].value_counts().sort_index().items()
        if pd.notna(m)
    ]
    severity = [
        {"severity_code": int(s), "count": int(c)}
        for s, c in df["Accident_Severity_C"].value_counts().sort_index().items()
    ]

    # Chainage 5 km bins
    df["chainage_bin_5km"] = (df["Accident_Location_A_Chainage_km"] // 5) * 5
    top_sections = [
        {
            "section_start_km": float(k),
            "section_label": f"{int(k)}-{int(k)+5} km",
            "count": int(c),
        }
        for k, c in df["chainage_bin_5km"].value_counts().head(10).items()
    ]

    return {
        "raw_records": raw_count,
        "unique_records": unique_count,
        "duplicates_removed": raw_count - unique_count,
        "chainage_min_km": float(df["Accident_Location_A_Chainage_km"].min()),
        "chainage_max_km": float(df["Accident_Location_A_Chainage_km"].max()),
        "hourly_distribution": hourly,
        "daily_distribution": daily,
        "monthly_distribution": monthly,
        "severity_distribution": severity,
        "top_chainage_sections": top_sections,
    }


def run_all_eda() -> dict[str, Any]:
    summary = {
        "chennai": analyze_chennai(),
        "tamil_nadu": analyze_tamil_nadu(),
        "states": analyze_states(),
        "cities": analyze_cities(),
        "collision_types": analyze_collision_types(),
        "highway": analyze_highway(),
    }
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PROCESSED_DIR / "eda_summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = run_all_eda()
    print(f"EDA complete. Chennai rows: {res['chennai']['rows']}, Highway unique: {res['highway']['unique_records']}")
