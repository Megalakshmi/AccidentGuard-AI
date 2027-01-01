import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.database import init_db
from backend.main import app

init_db()
client = TestClient(app)


def test_cities_and_model_metrics():
    c_res = client.get("/cities")
    assert c_res.status_code == 200
    assert c_res.json()["count"] >= 50

    m_res = client.get("/model/metrics")
    assert m_res.status_code == 200
    assert "random_forest" in m_res.json()["metrics"]


def test_predict_single_batch_and_history():
    payload = {
        "model_name": "random_forest",
        "day_of_week": 7,
        "chainage_km": 496.5,
        "hour": 22,
        "month": 6,
        "multi_vehicle": 1,
    }
    p_res = client.post("/predict", json=payload)
    assert p_res.status_code == 200
    data = p_res.json()
    assert data["predicted_severity_code"] in [1, 2, 3, 4]
    assert len(data["top_contributing_factors"]) == 5

    b_res = client.post("/predict/batch", json={"records": [payload, payload]})
    assert b_res.status_code == 200
    assert b_res.json()["count"] == 2

    h_res = client.get("/history?limit=5")
    assert h_res.status_code == 200
    assert h_res.json()["count"] >= 3


def test_predict_invalid_request():
    res = client.post("/predict", json={"chainage_km": -50, "hour": 99})
    assert res.status_code == 422
