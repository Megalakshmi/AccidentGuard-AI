from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml_engine.preprocessing.eda import run_all_eda

EDA_JSON = PROJECT_ROOT / "ml_engine" / "data" / "processed" / "eda_summary.json"

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def _get_eda_data() -> dict[str, Any]:
    if EDA_JSON.exists():
        return json.loads(EDA_JSON.read_text(encoding="utf-8"))
    return run_all_eda()


@router.get("/summary")
def get_analytics_summary():
    data = _get_eda_data()
    return {
        "chennai_total_accidents": data["chennai"]["total_accidents_sum"],
        "tamil_nadu_total_accidents": data["tamil_nadu"]["total_accidents_sum"],
        "states_2024_total": data["states"]["total_2024_accidents"],
        "cities_2024_total": data["cities"]["total_2024_accidents"],
        "highway_unique_records": data["highway"]["unique_records"],
        "highway_chainage_range_km": [
            data["highway"]["chainage_min_km"],
            data["highway"]["chainage_max_km"],
        ],
    }


@router.get("/trends")
def get_analytics_trends():
    data = _get_eda_data()
    return {
        "chennai": data["chennai"]["trends"],
        "tamil_nadu": data["tamil_nadu"]["trends"],
        "top_cities": data["cities"]["top_cities"],
        "top_states": data["states"]["top_states"],
        "collision_types": data["collision_types"]["distribution"],
    }


@router.get("/city/{city}")
def get_city_analytics(city: str):
    data = _get_eda_data()
    matches = [
        c for c in data["cities"]["all_cities"] if c["city"].lower() == city.strip().lower()
    ]
    if not matches:
        raise HTTPException(status_code=404, detail=f"City '{city}' not found in 2024 cities dataset.")
    result: dict[str, Any] = {"city_2024_stats": matches[0]}
    if city.strip().lower() == "chennai":
        result["chennai_historical_trends"] = data["chennai"]["trends"]
    return result


@router.get("/highway")
def get_highway_analytics():
    data = _get_eda_data()
    return data["highway"]
