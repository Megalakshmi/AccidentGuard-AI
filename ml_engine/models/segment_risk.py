from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_PATH = PROJECT_ROOT / "ml_engine" / "data" / "raw" / "ETP_4_New_Data_Accidents.csv"
EVAL_DIR = PROJECT_ROOT / "ml_engine" / "evaluation"


def build_segment_risk_ranking() -> list[dict[str, Any]]:
    """Rank 5 km highway chainage segments by historical accident frequency (relative risk, not probability)."""
    df = pd.read_csv(RAW_PATH, low_memory=False).drop_duplicates().reset_index(drop=True)
    df["chainage_bin_5km"] = ((df["Accident_Location_A_Chainage_km"] // 5) * 5).astype(float)

    grouped = (
        df.groupby("chainage_bin_5km")
        .agg(
            accident_count=("Accident_Severity_C", "count"),
            avg_severity_code=("Accident_Severity_C", "mean"),
        )
        .reset_index()
        .sort_values("accident_count", ascending=False)
    )

    max_count = float(grouped["accident_count"].max()) if len(grouped) > 0 else 1.0
    rankings: list[dict[str, Any]] = []
    for _, row in grouped.iterrows():
        rel_score = round(float(row["accident_count"] / max_count) * 100.0, 2)
        if rel_score >= 75:
            level = "CRITICAL"
        elif rel_score >= 50:
            level = "HIGH"
        elif rel_score >= 25:
            level = "MODERATE"
        else:
            level = "LOW"
        start_km = int(row["chainage_bin_5km"])
        rankings.append(
            {
                "segment_label": f"{start_km}-{start_km + 5} km",
                "chainage_start_km": start_km,
                "historical_accident_count": int(row["accident_count"]),
                "relative_risk_score": rel_score,
                "risk_level": level,
                "avg_severity_code": round(float(row["avg_severity_code"]), 2),
            }
        )

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    (EVAL_DIR / "segment_risk_ranking.json").write_text(json.dumps(rankings, indent=2), encoding="utf-8")
    return rankings


if __name__ == "__main__":
    res = build_segment_risk_ranking()
    print(f"Ranked {len(res)} segments. Top segment: {res[0]}")
