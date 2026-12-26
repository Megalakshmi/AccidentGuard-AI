from __future__ import annotations

import csv
import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "ml_engine" / "data" / "raw"


def detect_encoding_and_delimiter(path: Path) -> tuple[str, str]:
    raw_bytes = path.read_bytes()[:8192]
    encoding = "utf-8-sig" if raw_bytes.startswith(b"\xef\xbb\xbf") else "utf-8"
    try:
        sample = raw_bytes.decode(encoding)
    except UnicodeDecodeError:
        encoding = "latin-1"
        sample = raw_bytes.decode(encoding, errors="replace")
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        delimiter = dialect.delimiter
    except Exception:
        delimiter = ","
    return encoding, delimiter


def audit_all() -> dict:
    results = {"synthetic_files": [], "genuine_datasets": []}
    for path in sorted(RAW_DIR.glob("*.csv")):
        name = path.name
        if "synthetic" in name.lower():
            results["synthetic_files"].append({"filename": name, "size_bytes": path.stat().st_size})
            continue

        encoding, delimiter = detect_encoding_and_delimiter(path)
        df = pd.read_csv(path, encoding=encoding, sep=delimiter)

        missing = {
            str(col): int(df[col].isna().sum())
            for col in df.columns
            if df[col].isna().sum() > 0
        }
        duplicates = int(df.duplicated().sum())
        dtypes = {str(col): str(dtype) for col, dtype in df.dtypes.items()}

        # Detect years
        years = []
        for col in df.columns:
            if "year" in str(col).lower():
                vals = pd.to_numeric(df[col], errors="coerce").dropna().astype(int).unique().tolist()
                years = sorted(set(vals))
                break

        # Detect cities / states
        cities = []
        states = []
        for col in df.columns:
            cl = str(col).lower()
            if "city" in cl or "cities" in cl or "district" in cl:
                cities = sorted({str(v).strip() for v in df[col].dropna().unique() if str(v).strip()})
            if "state" in cl:
                states = sorted({str(v).strip() for v in df[col].dropna().unique() if str(v).strip()})

        # Geographical columns check
        cols_lower = {str(c).lower(): str(c) for c in df.columns}
        geo_check = {
            "has_latitude": any(k in cols_lower for k in ["latitude", "lat"]),
            "has_longitude": any(k in cols_lower for k in ["longitude", "lon", "lng"]),
            "has_location": any("location" in k or "place" in k for k in cols_lower),
            "has_city": any("city" in k or "cities" in k for k in cols_lower),
            "has_state": any("state" in k for k in cols_lower),
            "has_road_name": any("road" in k and "accident" not in k for k in cols_lower),
        }

        results["genuine_datasets"].append(
            {
                "filename": name,
                "size_bytes": path.stat().st_size,
                "encoding": encoding,
                "delimiter": repr(delimiter),
                "rows": int(len(df)),
                "columns": int(len(df.columns)),
                "column_names": [str(c) for c in df.columns],
                "missing_values": missing,
                "duplicate_records": duplicates,
                "available_years": years,
                "cities_count": len(cities),
                "cities_sample": cities[:15],
                "states_count": len(states),
                "states_sample": states[:15],
                "dtypes": dtypes,
                "geo_check": geo_check,
            }
        )
    return results


if __name__ == "__main__":
    report = audit_all()
    print(json.dumps(report, indent=2))
