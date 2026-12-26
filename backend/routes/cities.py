from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml_engine.preprocessing.eda import run_all_eda

EDA_JSON = PROJECT_ROOT / "ml_engine" / "data" / "processed" / "eda_summary.json"

router = APIRouter(tags=["Cities"])


@router.get("/cities")
def get_cities() -> dict[str, Any]:
    if EDA_JSON.exists():
        data = json.loads(EDA_JSON.read_text(encoding="utf-8"))
    else:
        data = run_all_eda()
    cities = data.get("cities", {}).get("all_cities", [])
    return {"count": len(cities), "cities": cities}
