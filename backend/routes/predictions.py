from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

import joblib
import numpy as np
import pandas as pd
import shap
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Prediction

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SAVED_MODELS_DIR = PROJECT_ROOT / "ml_engine" / "saved_models"
EVAL_DIR = PROJECT_ROOT / "ml_engine" / "evaluation"

FEATURE_COLS = [
    "Day_of_Week",
    "Accident_Location_A",
    "Accident_Location_A_Chainage_km",
    "Accident_Location_A_Chainage_km_RoadSide",
    "Road_Feature_E",
    "Road_Condition_F",
    "Weather_Conditions_H",
    "Vehicle_Type_Involved_J_V1",
    "hour",
    "month",
    "is_night",
    "is_peak_hour",
    "is_weekend",
    "multi_vehicle",
    "train_segment_accident_count",
]

SEVERITY_LABELS = {
    1: "Fatal / Code 1",
    2: "Grievous / Code 2",
    3: "Minor / Code 3",
    4: "Non-Injury / Code 4",
}

router = APIRouter(tags=["Predictions & Models"])

_MODEL_CACHE: dict[str, Any] = {}
_SEGMENT_CACHE: dict[int, dict[str, Any]] | None = None


def _get_model(model_name: str):
    if model_name not in _MODEL_CACHE:
        model_path = SAVED_MODELS_DIR / f"{model_name}_severity.joblib"
        if not model_path.exists():
            raise HTTPException(status_code=404, detail=f"Model '{model_name}' not found.")
        _MODEL_CACHE[model_name] = joblib.load(model_path)
    return _MODEL_CACHE[model_name]


def _get_segment_lookup() -> dict[int, dict[str, Any]]:
    global _SEGMENT_CACHE
    if _SEGMENT_CACHE is None:
        seg_path = EVAL_DIR / "segment_risk_ranking.json"
        if seg_path.exists():
            items = json.loads(seg_path.read_text(encoding="utf-8"))
            _SEGMENT_CACHE = {int(item["chainage_start_km"]): item for item in items}
        else:
            _SEGMENT_CACHE = {}
    return _SEGMENT_CACHE


class PredictRequest(BaseModel):
    model_name: Literal["random_forest", "xgboost", "decision_tree"] = "random_forest"
    day_of_week: int = Field(ge=1, le=7, default=1)
    accident_location_a: int = Field(default=2, ge=0)
    chainage_km: float = Field(ge=0.0, le=5000.0)
    road_side: int = Field(default=1, ge=0)
    road_feature: int = Field(default=2, ge=0)
    road_condition: int = Field(default=3, ge=0)
    weather_condition: int = Field(default=8, ge=0)
    vehicle_type_v1: int = Field(default=1, ge=0)
    hour: int = Field(ge=0, le=23, default=13)
    month: int = Field(ge=1, le=12, default=6)
    multi_vehicle: int = Field(ge=0, le=1, default=0)


class BatchPredictRequest(BaseModel):
    records: list[PredictRequest] = Field(..., min_length=1, max_length=100)


def _run_single_prediction(req: PredictRequest, db: Session) -> dict[str, Any]:
    model = _get_model(req.model_name)
    seg_lookup = _get_segment_lookup()
    bin_start = int((req.chainage_km // 5) * 5)
    seg_info = seg_lookup.get(bin_start, {})
    hist_count = int(seg_info.get("historical_accident_count", 0))
    rel_score = float(seg_info.get("relative_risk_score", 0.0))
    risk_level = str(seg_info.get("risk_level", "LOW"))

    row = {
        "Day_of_Week": req.day_of_week,
        "Accident_Location_A": req.accident_location_a,
        "Accident_Location_A_Chainage_km": req.chainage_km,
        "Accident_Location_A_Chainage_km_RoadSide": req.road_side,
        "Road_Feature_E": req.road_feature,
        "Road_Condition_F": req.road_condition,
        "Weather_Conditions_H": req.weather_condition,
        "Vehicle_Type_Involved_J_V1": req.vehicle_type_v1,
        "hour": req.hour,
        "month": req.month,
        "is_night": 1 if (req.hour >= 20 or req.hour < 6) else 0,
        "is_peak_hour": 1 if (7 <= req.hour <= 10 or 17 <= req.hour <= 20) else 0,
        "is_weekend": 1 if req.day_of_week in (1, 7) else 0,
        "multi_vehicle": req.multi_vehicle,
        "train_segment_accident_count": hist_count,
    }
    X = pd.DataFrame([row])[FEATURE_COLS]
    pred_idx = int(model.predict(X)[0])
    pred_code = pred_idx + 1
    pred_label = SEVERITY_LABELS.get(pred_code, f"Code {pred_code}")

    # SHAP explanation
    explainer = shap.TreeExplainer(model)
    shap_vals = explainer.shap_values(X)
    if isinstance(shap_vals, list):
        class_shap = shap_vals[pred_idx][0]
    else:
        arr = np.asarray(shap_vals)
        class_shap = arr[0, :, pred_idx] if arr.ndim == 3 else arr[0]

    top_factors = sorted(
        [
            {"feature": col, "shap_value": round(float(val), 4)}
            for col, val in zip(FEATURE_COLS, class_shap)
        ],
        key=lambda x: abs(x["shap_value"]),
        reverse=True,
    )[:5]

    record = Prediction(
        model_used=req.model_name,
        chainage_km=req.chainage_km,
        hour=req.hour,
        day_of_week=req.day_of_week,
        predicted_severity_code=pred_code,
        predicted_severity_label=pred_label,
        segment_relative_risk_score=rel_score,
        segment_risk_level=risk_level,
        shap_explanation_json=json.dumps(top_factors),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "prediction_id": record.id,
        "model_used": req.model_name,
        "predicted_severity_code": pred_code,
        "predicted_severity_label": pred_label,
        "segment_relative_risk_score": rel_score,
        "segment_risk_level": risk_level,
        "note": "Relative risk score is based on historical segment frequency, not a calibrated accident probability.",
        "top_contributing_factors": top_factors,
    }


@router.post("/predict")
def predict_single(req: PredictRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    return _run_single_prediction(req, db)


@router.post("/predict/batch")
def predict_batch(req: BatchPredictRequest, db: Session = Depends(get_db)) -> dict[str, Any]:
    results = [_run_single_prediction(item, db) for item in req.records]
    return {"count": len(results), "predictions": results}


@router.get("/history")
def get_prediction_history(
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = db.query(Prediction).order_by(Prediction.id.desc()).limit(limit).all()
    items = [
        {
            "id": r.id,
            "created_at": r.created_at.isoformat(),
            "model_used": r.model_used,
            "chainage_km": r.chainage_km,
            "hour": r.hour,
            "day_of_week": r.day_of_week,
            "predicted_severity_code": r.predicted_severity_code,
            "predicted_severity_label": r.predicted_severity_label,
            "segment_relative_risk_score": r.segment_relative_risk_score,
            "segment_risk_level": r.segment_risk_level,
            "top_contributing_factors": json.loads(r.shap_explanation_json) if r.shap_explanation_json else [],
        }
        for r in rows
    ]
    return {"count": len(items), "history": items}


@router.get("/model/metrics")
def get_model_metrics() -> dict[str, Any]:
    metrics_path = EVAL_DIR / "model_metrics.json"
    if not metrics_path.exists():
        raise HTTPException(status_code=404, detail="Model metrics not found.")
    return json.loads(metrics_path.read_text(encoding="utf-8"))
