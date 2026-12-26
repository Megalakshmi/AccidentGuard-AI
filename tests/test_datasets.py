import io
import sys
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
from main import app

client = TestClient(app)


def test_csv_upload_and_preprocessing():
    # Clearly labeled synthetic test data for unit testing only
    csv_content = (
        "id,city_name,lat,lng,date,time,severity,vehicles_involved\n"
        "SYNTH-1,Bangalore,12.9716,77.5946,2023-05-10,14:30,Serious,2\n"
        "SYNTH-1,Bangalore,12.9716,77.5946,2023-05-10,14:30,Serious,2\n"
        "SYNTH-2,Madras,13.0827,80.2707,2023-06-15,09:15,Minor,1\n"
        "SYNTH-3,Delhi,99.9999,77.2090,2023-07-01,22:00,Fatal,3\n"
    )
    res = client.post(
        "/datasets/upload",
        files={"file": ("synthetic_test.csv", csv_content.encode("utf-8"), "text/csv")},
    )
    assert res.status_code == 200
    data = res.json()["dataset"]
    assert data["validation"]["total_records"] == 4
    assert data["validation"]["duplicate_records"] == 1
    assert data["validation"]["invalid_coordinates"] == 1
    assert data["preprocessing"]["duplicates_removed"] == 1
    assert data["preprocessing"]["invalid_coordinates_removed"] == 1
    assert data["preprocessing"]["final_records"] == 2


def test_excel_upload():
    df = pd.DataFrame(
        [
            {"city": "Mumbai", "latitude": 19.0760, "longitude": 72.8777, "severity": "Minor"},
            {"city": "Kochi", "latitude": 9.9312, "longitude": 76.2673, "severity": "Serious"},
        ]
    )
    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    buf.seek(0)

    res = client.post(
        "/datasets/upload",
        files={
            "file": (
                "synthetic_test.xlsx",
                buf.read(),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert res.status_code == 200
    assert res.json()["dataset"]["validation"]["total_records"] == 2


def test_invalid_file_upload():
    res = client.post(
        "/datasets/upload",
        files={"file": ("bad.txt", b"not a dataset", "text/plain")},
    )
    assert res.status_code == 400


def test_empty_file_upload():
    res = client.post(
        "/datasets/upload",
        files={"file": ("empty.csv", b"", "text/csv")},
    )
    assert res.status_code == 400


def test_missing_columns_and_get_endpoints():
    csv_content = "city,year,total_accidents\nChennai,2022,5000\n"
    res = client.post(
        "/datasets/upload",
        files={"file": ("synthetic_minimal.csv", csv_content.encode("utf-8"), "text/csv")},
    )
    assert res.status_code == 200
    assert len(res.json()["dataset"]["validation"]["warnings"]) >= 1

    assert client.get("/datasets").status_code == 200
    assert client.get("/datasets/summary").status_code == 200
    assert client.get("/datasets/validation").status_code == 200
    assert client.get("/datasets/columns").status_code == 200
