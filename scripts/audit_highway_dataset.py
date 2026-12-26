from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

TARGET = Path(__file__).resolve().parent.parent / "ml_engine" / "data" / "raw" / "ETP_4_New_Data_Accidents.csv"


def main() -> None:
    if not TARGET.exists():
        print(json.dumps({"exists": False, "path": str(TARGET)}))
        return

    df = pd.read_csv(TARGET, low_memory=False)
    missing = {
        str(col): {"count": int(df[col].isna().sum()), "pct": round(float(df[col].isna().mean() * 100), 2)}
        for col in df.columns
        if df[col].isna().sum() > 0
    }

    # Check for Chengapally / Walayar across all string columns
    chengapally_walayar_matches = {}
    for col in df.select_dtypes(include=["object", "string"]).columns:
        mask = df[col].astype(str).str.contains("chengapally|walayar", case=False, na=False)
        cnt = int(mask.sum())
        if cnt > 0:
            chengapally_walayar_matches[str(col)] = {
                "count": cnt,
                "sample_values": df.loc[mask, col].dropna().unique().tolist()[:5],
            }

    cols_lower = [str(c).lower() for c in df.columns]
    report = {
        "exists": True,
        "size_bytes": TARGET.stat().st_size,
        "total_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "columns": [str(c) for c in df.columns],
        "dtypes": {str(c): str(dt) for c, dt in df.dtypes.items()},
        "duplicate_records": int(df.duplicated().sum()),
        "missing_values": missing,
        "has_latitude": any(k in cols_lower for k in ["latitude", "lat"]),
        "has_longitude": any(k in cols_lower for k in ["longitude", "lon", "lng"]),
        "chengapally_walayar_matches": chengapally_walayar_matches,
        "sample_row": df.head(1).to_dict(orient="records")[0] if len(df) > 0 else {},
    }
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
