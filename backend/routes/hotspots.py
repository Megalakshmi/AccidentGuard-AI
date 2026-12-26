from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml_engine.models.hotspot_detection import detect_chainage_hotspots

HOTSPOTS_JSON = PROJECT_ROOT / "ml_engine" / "evaluation" / "hotspot_clusters.json"

router = APIRouter(prefix="/hotspots", tags=["Hotspots"])


class HotspotDetectRequest(BaseModel):
    eps_km: float = Field(default=2.0, gt=0.1, le=50.0)
    min_samples: int = Field(default=25, ge=2, le=500)
    k_clusters: int = Field(default=6, ge=2, le=20)


@router.get("")
def get_hotspots() -> dict[str, Any]:
    if HOTSPOTS_JSON.exists():
        return json.loads(HOTSPOTS_JSON.read_text(encoding="utf-8"))
    return detect_chainage_hotspots()


@router.post("/detect")
def run_hotspot_detection(req: HotspotDetectRequest) -> dict[str, Any]:
    return detect_chainage_hotspots(
        eps_km=req.eps_km,
        min_samples=req.min_samples,
        k_clusters=req.k_clusters,
    )
