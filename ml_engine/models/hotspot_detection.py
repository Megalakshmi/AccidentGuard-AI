from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, KMeans

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_PATH = PROJECT_ROOT / "ml_engine" / "data" / "raw" / "ETP_4_New_Data_Accidents.csv"
EVAL_DIR = PROJECT_ROOT / "ml_engine" / "evaluation"


def _classify_risk(relative_score: float) -> str:
    if relative_score >= 75.0:
        return "CRITICAL"
    if relative_score >= 50.0:
        return "HIGH"
    if relative_score >= 25.0:
        return "MODERATE"
    return "LOW"


def detect_chainage_hotspots(
    df: pd.DataFrame | None = None,
    eps_km: float = 2.0,
    min_samples: int = 25,
    k_clusters: int = 6,
) -> dict[str, Any]:
    """Run DBSCAN and K-Means on highway chainage (km) without fabricating GPS coordinates."""
    if df is None:
        df = pd.read_csv(RAW_PATH, low_memory=False).drop_duplicates().reset_index(drop=True)

    if df.empty or "Accident_Location_A_Chainage_km" not in df.columns:
        return {
            "status": "empty_or_missing_chainage",
            "valid_records": 0,
            "invalid_chainage_dropped": 0,
            "dbscan_clusters": [],
            "kmeans_clusters": [],
            "top_10_segments": [],
        }

    chainage = pd.to_numeric(df["Accident_Location_A_Chainage_km"], errors="coerce")
    valid_mask = chainage.notna() & (chainage >= 0) & (chainage <= 5000)
    invalid_dropped = int((~valid_mask).sum())
    valid_chainage = chainage[valid_mask].to_numpy().reshape(-1, 1)

    if len(valid_chainage) == 0:
        return {
            "status": "no_valid_chainage",
            "valid_records": 0,
            "invalid_chainage_dropped": invalid_dropped,
            "dbscan_clusters": [],
            "kmeans_clusters": [],
            "top_10_segments": [],
        }

    # 1. DBSCAN
    db_labels = DBSCAN(eps=eps_km, min_samples=min_samples).fit_predict(valid_chainage)
    db_df = pd.DataFrame({"chainage": valid_chainage.flatten(), "cluster": db_labels})
    db_valid = db_df[db_df["cluster"] != -1]
    noise_count = int((db_df["cluster"] == -1).sum())

    db_clusters: list[dict[str, Any]] = []
    if not db_valid.empty:
        grouped = db_valid.groupby("cluster")["chainage"].agg(["count", "min", "max", "mean"]).reset_index()
        max_cnt = float(grouped["count"].max())
        for _, r in grouped.sort_values("count", ascending=False).iterrows():
            rel = round(float(r["count"] / max_cnt) * 100.0, 2)
            db_clusters.append(
                {
                    "cluster_id": int(r["cluster"]),
                    "chainage_start_km": round(float(r["min"]), 2),
                    "chainage_end_km": round(float(r["max"]), 2),
                    "center_km": round(float(r["mean"]), 2),
                    "accident_count": int(r["count"]),
                    "relative_risk_score": rel,
                    "risk_category": _classify_risk(rel),
                }
            )

    # 2. K-Means
    n_k = min(k_clusters, len(valid_chainage))
    km_labels = KMeans(n_clusters=n_k, random_state=42, n_init=10).fit_predict(valid_chainage)
    km_df = pd.DataFrame({"chainage": valid_chainage.flatten(), "cluster": km_labels})
    km_grouped = km_df.groupby("cluster")["chainage"].agg(["count", "min", "max", "mean"]).reset_index()
    km_max = float(km_grouped["count"].max())
    km_clusters: list[dict[str, Any]] = []
    for _, r in km_grouped.sort_values("count", ascending=False).iterrows():
        rel = round(float(r["count"] / km_max) * 100.0, 2)
        km_clusters.append(
            {
                "cluster_id": int(r["cluster"]),
                "chainage_start_km": round(float(r["min"]), 2),
                "chainage_end_km": round(float(r["max"]), 2),
                "center_km": round(float(r["mean"]), 2),
                "accident_count": int(r["count"]),
                "relative_risk_score": rel,
                "risk_category": _classify_risk(rel),
            }
        )

    # Top 10 5-km segments
    bins = (valid_chainage.flatten() // 5) * 5
    bin_counts = pd.Series(bins).value_counts()
    top_10 = [
        {
            "segment_label": f"{int(k)}-{int(k)+5} km",
            "accident_count": int(c),
        }
        for k, c in bin_counts.head(10).items()
    ]

    result = {
        "status": "completed",
        "method": "Highway Chainage-Based Hotspot Detection (No GPS Coordinates)",
        "valid_records": int(len(valid_chainage)),
        "invalid_chainage_dropped": invalid_dropped,
        "dbscan_params": {"eps_km": eps_km, "min_samples": min_samples},
        "dbscan_noise_records": noise_count,
        "dbscan_clusters": db_clusters,
        "kmeans_params": {"k_clusters": n_k},
        "kmeans_clusters": km_clusters,
        "top_10_segments": top_10,
    }

    if df is None:
        EVAL_DIR.mkdir(parents=True, exist_ok=True)
        (EVAL_DIR / "hotspot_clusters.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    res = detect_chainage_hotspots()
    print(f"DBSCAN clusters: {len(res['dbscan_clusters'])}, K-Means clusters: {len(res['kmeans_clusters'])}")
