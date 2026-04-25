"""
Prediction Blueprint — /api/predict
  POST /all      — run all four disease models
  GET  /history  — list past predictions for current user
  GET  /<id>     — get a single prediction
"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..services.prediction_service import run_all_predictions
from ..models.prediction import Prediction
from ..utils.validators import validate_health_inputs
from ..utils.helpers import api_response

prediction_bp = Blueprint("prediction", __name__)


@prediction_bp.post("/all")
@jwt_required()
def predict_all():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}

    if not data:
        return api_response(status=400, error="No input data provided.")

    # Validate numeric ranges
    ok, msg = validate_health_inputs(data)
    if not ok:
        return api_response(status=422, error=msg)

    result = run_all_predictions(user_id, data)
    return api_response(data=result, message="Prediction complete.")


@prediction_bp.get("/history")
@jwt_required()
def history():
    user_id = int(get_jwt_identity())
    records = (
        Prediction.query
        .filter_by(user_id=user_id)
        .order_by(Prediction.created_at.desc())
        .limit(20)
        .all()
    )
    return api_response(data={"predictions": [r.to_dict() for r in records]})


@prediction_bp.get("/<int:pred_id>")
@jwt_required()
def get_prediction(pred_id):
    user_id = int(get_jwt_identity())
    record  = Prediction.query.filter_by(id=pred_id, user_id=user_id).first()
    if not record:
        return api_response(status=404, error="Prediction not found.")
    return api_response(data={"prediction": record.to_dict()})
