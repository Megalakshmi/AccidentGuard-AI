import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
from main import app

client = TestClient(app)


def test_analytics_summary():
    res = client.get("/analytics/summary")
    assert res.status_code == 200
    data = res.json()
    assert data["highway_unique_records"] == 4053
    assert data["chennai_total_accidents"] > 0


def test_analytics_trends():
    res = client.get("/analytics/trends")
    assert res.status_code == 200
    data = res.json()
    assert len(data["chennai"]) == 28
    assert len(data["top_cities"]) > 0


def test_analytics_city_chennai():
    res = client.get("/analytics/city/Chennai")
    assert res.status_code == 200
    data = res.json()
    assert data["city_2024_stats"]["city"] == "Chennai"
    assert len(data["chennai_historical_trends"]) == 28


def test_analytics_highway():
    res = client.get("/analytics/highway")
    assert res.status_code == 200
    data = res.json()
    assert data["unique_records"] == 4053
    assert len(data["top_chainage_sections"]) > 0
