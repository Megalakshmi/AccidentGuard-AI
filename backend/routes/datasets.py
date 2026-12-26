from __future__ import annotations

import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, HTTPException, Query, UploadFile

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml_engine.preprocessing.ingestion import CANONICAL_COLUMNS, ingest_dataset_file

RAW_DIR = PROJECT_ROOT / "ml_engine" / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "ml_engine" / "data" / "processed"
ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}

router = APIRouter(prefix="/datasets", tags=["Datasets"])


def _load_all_metadata() -> list[dict[str, Any]]:
    if not PROCESSED_DIR.exists():
        return []
    items: list[dict[str, Any]] = []
    for meta_file in sorted(PROCESSED_DIR.glob("*_meta.json"), reverse=True):
        try:
            items.append(json.loads(meta_file.read_text(encoding="utf-8")))
        except Exception:
            continue
    items.sort(key=lambda x: x.get("uploaded_at", ""), reverse=True)
    return items


@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{suffix}'. Allowed formats: .csv, .xlsx, .xls",
        )

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    unique_stem = f"{timestamp}_{uuid.uuid4().hex[:6]}_{Path(file.filename).stem}"
    raw_path = RAW_DIR / f"{unique_stem}{suffix}"
    raw_path.write_bytes(content)

    try:
        metadata = ingest_dataset_file(
            raw_file_path=raw_path,
            processed_dir=PROCESSED_DIR,
            original_filename=file.filename,
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Failed to process dataset: {exc}") from exc

    return {
        "message": "Dataset uploaded, validated, and preprocessed successfully.",
        "dataset": metadata,
    }


@router.get("")
def list_datasets():
    datasets = _load_all_metadata()
    return {"count": len(datasets), "datasets": datasets}


@router.get("/summary")
def get_datasets_summary():
    datasets = _load_all_metadata()
    total_records = sum(d.get("validation", {}).get("total_records", 0) for d in datasets)
    total_valid = sum(d.get("validation", {}).get("valid_records", 0) for d in datasets)
    cities = sorted(
        {c for d in datasets for c in d.get("validation", {}).get("available_cities", [])}
    )
    years = sorted(
        {y for d in datasets for y in d.get("validation", {}).get("available_years", [])}
    )
    return {
        "total_datasets": len(datasets),
        "total_records": total_records,
        "total_valid_records": total_valid,
        "cities_covered": cities,
        "years_covered": years,
    }


@router.get("/validation")
def get_dataset_validation(dataset_id: str | None = Query(default=None)):
    datasets = _load_all_metadata()
    if not datasets:
        return {"dataset_id": None, "validation": None, "preprocessing": None}

    target = datasets[0]
    if dataset_id:
        matches = [d for d in datasets if d.get("dataset_id") == dataset_id]
        if not matches:
            raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")
        target = matches[0]

    return {
        "dataset_id": target.get("dataset_id"),
        "original_filename": target.get("original_filename"),
        "validation": target.get("validation"),
        "preprocessing": target.get("preprocessing"),
    }


@router.get("/columns")
def get_dataset_columns(dataset_id: str | None = Query(default=None)):
    datasets = _load_all_metadata()
    if not datasets:
        return {
            "canonical_columns": CANONICAL_COLUMNS,
            "dataset_id": None,
            "available_columns": [],
            "column_mapping": {},
        }

    target = datasets[0]
    if dataset_id:
        matches = [d for d in datasets if d.get("dataset_id") == dataset_id]
        if not matches:
            raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")
        target = matches[0]

    validation = target.get("validation", {})
    return {
        "canonical_columns": CANONICAL_COLUMNS,
        "dataset_id": target.get("dataset_id"),
        "available_columns": validation.get("available_features", []),
        "column_mapping": validation.get("column_mapping", {}),
    }
