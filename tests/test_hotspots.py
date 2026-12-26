import sys
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from main import app
from ml_engine.models.hotspot_detection import detect_chainage_hotspots

client = TestClient(app)


def test_hotspots_api_get_and_post():
    res = client.get("/hotspots")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "completed"
    assert len(data["dbscan_clusters"]) > 0
    assert len(data["kmeans_clusters"]) >= 2

    post_res = client.post("/hotspots/detect", json={"eps_km": 2.0, "min_samples": 25, "k_clusters": 5})
    assert post_res.status_code == 200
    assert len(post_res.json()["kmeans_clusters"]) == 5


def test_hotspots_empty_and_invalid_chainage():
    empty_res = detect_chainage_hotspots(pd.DataFrame())
    assert empty_res["status"] == "empty_or_missing_chainage"

    bad_df = pd.DataFrame({"Accident_Location_A_Chainage_km": [None, -10.0, 99999.0, 120.5, 121.0]})
    res = detect_chainage_hotspots(bad_df, eps_km=2.0, min_samples=2, k_clusters=2)
    assert res["valid_records"] == 2
    assert res["invalid_chainage_dropped"] == 3
