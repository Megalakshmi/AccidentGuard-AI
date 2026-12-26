import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAVED_MODELS_DIR = PROJECT_ROOT / "ml_engine" / "saved_models"
EVAL_DIR = PROJECT_ROOT / "ml_engine" / "evaluation"


def test_saved_models_and_metrics_exist():
    assert (SAVED_MODELS_DIR / "decision_tree_severity.joblib").exists()
    assert (SAVED_MODELS_DIR / "random_forest_severity.joblib").exists()
    assert (SAVED_MODELS_DIR / "xgboost_severity.joblib").exists()
    assert (EVAL_DIR / "model_metrics.json").exists()
    assert (EVAL_DIR / "shap_summary.png").exists()
    assert (EVAL_DIR / "segment_risk_ranking.json").exists()

    metrics = json.loads((EVAL_DIR / "model_metrics.json").read_text(encoding="utf-8"))
    assert metrics["train_records"] == 3248
    assert metrics["test_records"] == 805
    assert "random_forest" in metrics["metrics"]
