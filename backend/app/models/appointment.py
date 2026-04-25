from ..extensions import db


class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    doctor_name = db.Column(db.String(120), nullable=False)
    speciality = db.Column(db.String(120), default="")
    date = db.Column(db.String(50), nullable=False)
    time = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text, default="")
    status = db.Column(db.String(50), default="booked")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "doctor_name": self.doctor_name,
            "speciality": self.speciality,
            "date": self.date,
            "time": self.time,
            "notes": self.notes,
            "status": self.status,
        }
