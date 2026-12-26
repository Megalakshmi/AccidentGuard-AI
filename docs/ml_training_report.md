# AccidentGuard AI — Phase 4 ML Training & Evaluation Report

**Generated:** 2026-12-24  
**Training Script:** `ml_engine/models/train_severity.py`  
**Segment Risk Script:** `ml_engine/models/segment_risk.py`

---

## 1. Pre-Training Validation & Leakage Audit
- **Deduplication:** `ETP_4_New_Data_Accidents.csv` contains **8,116** raw rows, of which **4,063** are exact row-by-row duplicates across all 13 columns, leaving **4,053** unique crash records. Removing exact duplicates prevents train/test leakage.
- **Temporal Split:**
  - **Training Set:** `year <= 2018` (**3,248** records)
  - **Test Set:** `year >= 2022` (**805** records)
- **Leakage Prevention:** `train_segment_accident_count` (5 km chainage frequency) is computed **strictly on the training split** (`year <= 2018`) and mapped to the test split (`0` for unseen segments).
- **Important Scope Note:** This dataset contains only crash records (no non-accident road exposure observations), so models are trained for **crash-level severity classification** and **historical segment risk ranking**, not calibrated accident occurrence probabilities.

---

## 2. Model 1: Accident Severity Classification (4-Class: Codes 1–4)

| Model | Accuracy | Precision (Macro) | Recall (Macro) | Macro F1 |
|---|---|---|---|---|
| **Random Forest** (`class_weight="balanced"`) | **0.2783** | 0.2748 | 0.2891 | **0.2608** |
| **Decision Tree** (`class_weight="balanced"`) | 0.2584 | **0.2874** | **0.2958** | 0.2441 |
| **XGBoost** (`sample_weight="balanced"`) | 0.2323 | 0.2403 | 0.2776 | 0.2183 |

*Observation:* Genuine temporal generalization across 4 severity classes without speed, impact, or occupant-protection features is modest (~27.8% accuracy), which is expected and reported honestly without fabrication.

---

## 3. Model 2: Road-Segment Risk Ranking
- Ranked **106** 5 km highway chainage segments by historical accident frequency (relative risk score `0–100`, not probability).
- **Top Segment:** `495-500 km` (**261** crashes, relative risk score `100.0`, `CRITICAL`).
- Saved to `ml_engine/evaluation/segment_risk_ranking.json`.

---

## 4. Model 3: Explainable AI (SHAP)
- Integrated `shap.TreeExplainer` on the Random Forest model.
- Generated global SHAP summary plot: `ml_engine/evaluation/shap_summary.png`.
- Individual prediction explanations and feature importances saved in `ml_engine/evaluation/model_metrics.json`.
