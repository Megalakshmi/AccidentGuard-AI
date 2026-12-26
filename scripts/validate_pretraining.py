from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RAW_PATH = Path(__file__).resolve().parent.parent / "ml_engine" / "data" / "raw" / "ETP_4_New_Data_Accidents.csv"


def main() -> None:
    df = pd.read_csv(RAW_PATH, low_memory=False)
    dup_mask = df.duplicated(keep="first")
    exact_dups = int(dup_mask.sum())
    unique_rows = int(len(df) - exact_dups)

    # Check severity distribution
    sev_counts = df.drop_duplicates()["Accident_Severity_C"].value_counts().sort_index().to_dict()

    # Check temporal range
    parsed_dates = pd.to_datetime(df.drop_duplicates()["Date"], dayfirst=True, errors="coerce")
    years = parsed_dates.dt.year.value_counts().sort_index().to_dict()

    report = {
        "raw_records": int(len(df)),
        "exact_duplicate_rows": exact_dups,
        "unique_records": unique_rows,
        "deduplication_note": "Exact duplicates across all 13 columns (same Date, Time, Chainage, Severity, Causes, Vehicles). Removing them prevents train/test leakage from identical repeated rows.",
        "severity_distribution_unique": {str(k): int(v) for k, v in sev_counts.items()},
        "year_distribution_unique": {str(int(k)): int(v) for k, v in years.items() if pd.notna(k)},
        "leakage_check": {
            "segment_accident_count_in_phase3": "Computed on full dataset — MUST be recomputed using only training split in Phase 4 to prevent future-information leakage.",
            "Causes_D": "Post-crash/investigation cause code; included as a feature only when available, or noted if used.",
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
