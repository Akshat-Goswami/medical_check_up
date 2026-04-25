"""
Report Blueprint — /api/report
  POST /generate  — generate and return PDF for a prediction
"""
import os
from flask import Blueprint, send_file, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..services.report_service import generate_pdf
from ..models.prediction import Prediction
from ..models.user import User
from ..utils.helpers import api_response

report_bp = Blueprint("report", __name__)


@report_bp.post("/generate")
@jwt_required()
def generate_report():
    user_id = int(get_jwt_identity())
    data    = request.get_json(silent=True) or {}
    pred_id = data.get("prediction_id")

    if not pred_id:
        return api_response(status=400, error="prediction_id is required.")

    prediction = Prediction.query.filter_by(id=pred_id, user_id=user_id).first()
    if not prediction:
        return api_response(status=404, error="Prediction not found.")

    user = User.query.get(user_id)
    filepath = generate_pdf(
        username=user.username,
        prediction_data=prediction.to_dict(),
    )

    return send_file(
        filepath,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=os.path.basename(filepath),
    )
