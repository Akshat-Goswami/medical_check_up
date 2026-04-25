"""
Prediction Service — orchestrates the full ML prediction pipeline:
  Input → Preprocess → Predict → SHAP → Gemini → Store
"""
import json
from flask import current_app

from ..ml_core.model_loader import get_model
from ..ml_core.preprocessor import PREPROCESSORS
from ..ml_core.shap_explainer import explain
from ..services.gemini_service import generate_explanation
from ..models.prediction import Prediction
from ..extensions import db


def run_all_predictions(user_id: int, raw_data: dict) -> dict:
    """
    Run predictions for all four diseases.

    Returns a dict with scores, SHAP explanations, and AI text.
    """
    scores = {}
    shap_results = {}

    # ── Run each disease model
    for disease, (preprocess_fn, feature_names) in PREPROCESSORS.items():
        try:
            X = preprocess_fn(raw_data)
            model = get_model(disease)

            # Probability of positive class (disease present), scaled 0–100
            prob = model.predict_proba(X)[0][1]
            scores[disease] = round(float(prob) * 100, 1)

            # SHAP explanation
            shap_results[disease] = explain(model, X, feature_names)

        except Exception as e:
            current_app.logger.error(f"Prediction error [{disease}]: {e}")
            scores[disease] = 0.0
            shap_results[disease] = {"top_factors": [], "impact": []}

    # ── Gemini AI explanation
    top_factors_summary = {
        d: r["top_factors"][:3] for d, r in shap_results.items()
    }
    ai_text = generate_explanation(scores, top_factors_summary, raw_data)

    # ── Persist to DB
    try:
        record = Prediction(
            user_id=user_id,
            input_data=json.dumps(raw_data),
            diabetes_score=scores.get("diabetes"),
            heart_score=scores.get("heart"),
            liver_score=scores.get("liver"),
            kidney_score=scores.get("kidney"),
            ai_explanation=ai_text,
            shap_factors=json.dumps(shap_results),
        )
        db.session.add(record)
        db.session.commit()
        prediction_id = record.id
    except Exception as e:
        current_app.logger.error(f"DB save error: {e}")
        db.session.rollback()
        prediction_id = None

    return {
        "prediction_id": prediction_id,
        "scores": scores,
        "shap": shap_results,
        "ai_explanation": ai_text,
    }
