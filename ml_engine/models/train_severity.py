from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.tree import DecisionTreeClassifier
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_PATH = PROJECT_ROOT / "ml_engine" / "data" / "raw" / "ETP_4_New_Data_Accidents.csv"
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


def prepare_temporal_splits() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(RAW_PATH, low_memory=False).drop_duplicates().reset_index(drop=True)

    parsed_date = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
    parsed_time = pd.to_datetime(df["Time_of_Accident"], format="%H:%M", errors="coerce")

    df["year"] = parsed_date.dt.year.fillna(0).astype(int)
    df["month"] = parsed_date.dt.month.fillna(0).astype(int)
    df["hour"] = parsed_time.dt.hour.fillna(-1).astype(int)
    df["is_night"] = ((df["hour"] >= 20) | ((df["hour"] >= 0) & (df["hour"] < 6))).astype(int)
    df["is_peak_hour"] = (df["hour"].between(7, 10) | df["hour"].between(17, 20)).astype(int)
    df["is_weekend"] = df["Day_of_Week"].isin([1, 7]).astype(int)
    df["multi_vehicle"] = df["Vehicle_Type_Involved_J_V2"].notna().astype(int)
    df["chainage_bin_5km"] = ((df["Accident_Location_A_Chainage_km"] // 5) * 5).astype(float)

    train_df = df[df["year"] <= 2018].copy()
    test_df = df[df["year"] >= 2022].copy()

    # Compute historical segment accident count ONLY on train_df to prevent future leakage
    seg_counts = train_df["chainage_bin_5km"].value_counts().to_dict()
    train_df["train_segment_accident_count"] = train_df["chainage_bin_5km"].map(seg_counts).fillna(0).astype(int)
    test_df["train_segment_accident_count"] = test_df["chainage_bin_5km"].map(seg_counts).fillna(0).astype(int)

    return train_df, test_df


def evaluate_model(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, Any]:
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision_macro": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "recall_macro": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def train_and_evaluate() -> dict[str, Any]:
    SAVED_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    EVAL_DIR.mkdir(parents=True, exist_ok=True)

    train_df, test_df = prepare_temporal_splits()
    X_train = train_df[FEATURE_COLS].fillna(-1)
    X_test = test_df[FEATURE_COLS].fillna(-1)

    # Map severity codes {1,2,3,4} -> {0,1,2,3} for XGBoost compatibility
    y_train = (train_df["Accident_Severity_C"].astype(int) - 1).to_numpy()
    y_test = (test_df["Accident_Severity_C"].astype(int) - 1).to_numpy()
    sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)

    models = {
        "decision_tree": DecisionTreeClassifier(
            max_depth=8, class_weight="balanced", random_state=42
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=150, max_depth=12, class_weight="balanced", random_state=42, n_jobs=-1
        ),
        "xgboost": XGBClassifier(
            n_estimators=150,
            max_depth=6,
            learning_rate=0.08,
            eval_metric="mlogloss",
            random_state=42,
            n_jobs=-1,
        ),
    }

    results: dict[str, Any] = {}
    for name, model in models.items():
        if name == "xgboost":
            model.fit(X_train, y_train, sample_weight=sample_weights)
        else:
            model.fit(X_train, y_train)
        preds = model.predict(X_test)
        results[name] = evaluate_model(y_test, preds)
        joblib.dump(model, SAVED_MODELS_DIR / f"{name}_severity.joblib")

    # Select best model by macro_f1
    best_name = max(results.keys(), key=lambda k: results[k]["macro_f1"])
    best_model = models[best_name]

    # Feature importance from Random Forest
    rf_model = models["random_forest"]
    rf_importances = [
        {"feature": col, "importance": round(float(imp), 4)}
        for col, imp in sorted(
            zip(FEATURE_COLS, rf_model.feature_importances_),
            key=lambda x: x[1],
            reverse=True,
        )
    ]

    # SHAP explainability on a sample of test set using Random Forest TreeExplainer
    explainer = shap.TreeExplainer(rf_model)
    X_sample = X_test.iloc[:200]
    shap_values = explainer.shap_values(X_sample)

    plt.figure(figsize=(8, 5))
    shap.summary_plot(shap_values, X_sample, show=False, plot_type="bar")
    plt.tight_layout()
    shap_plot_path = EVAL_DIR / "shap_summary.png"
    plt.savefig(shap_plot_path, dpi=150)
    plt.close()

    # Individual prediction explanation (first test sample)
    single_x = X_test.iloc[[0]]
    single_pred = int(rf_model.predict(single_x)[0]) + 1
    single_shap = explainer.shap_values(single_x)
    if isinstance(single_shap, list):
        class_shap = single_shap[single_pred - 1][0]
    else:
        arr = np.asarray(single_shap)
        class_shap = arr[0, :, single_pred - 1] if arr.ndim == 3 else arr[0]

    top_contributors = sorted(
        [
            {"feature": col, "shap_value": round(float(val), 4)}
            for col, val in zip(FEATURE_COLS, class_shap)
        ],
        key=lambda x: abs(x["shap_value"]),
        reverse=True,
    )[:5]

    metadata = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset": "ETP_4_New_Data_Accidents.csv (deduplicated)",
        "train_records": int(len(train_df)),
        "test_records": int(len(test_df)),
        "split_strategy": "Temporal split: train <= 2018, test >= 2022",
        "features": FEATURE_COLS,
        "best_model": best_name,
        "metrics": results,
        "rf_feature_importance": rf_importances,
        "sample_shap_explanation": {
            "predicted_severity_code": single_pred,
            "top_contributors": top_contributors,
        },
        "shap_summary_plot": str(shap_plot_path),
    }

    (EVAL_DIR / "model_metrics.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


if __name__ == "__main__":
    out = train_and_evaluate()
    print(json.dumps(out["metrics"], indent=2))
