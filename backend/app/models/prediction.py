from datetime import datetime

from ..extensions import db


class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    input_data = db.Column(db.Text, nullable=False)
    diabetes_score = db.Column(db.Float, default=0.0)
    heart_score = db.Column(db.Float, default=0.0)
    liver_score = db.Column(db.Float, default=0.0)
    kidney_score = db.Column(db.Float, default=0.0)
    ai_explanation = db.Column(db.Text, default="")
    shap_factors = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "input_data": self.input_data,
            "diabetes_score": self.diabetes_score,
            "heart_score": self.heart_score,
            "liver_score": self.liver_score,
            "kidney_score": self.kidney_score,
            "ai_explanation": self.ai_explanation,
            "shap_factors": self.shap_factors,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
