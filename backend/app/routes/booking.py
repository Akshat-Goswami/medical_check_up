"""
Booking Blueprint — /api/appointment
  POST /book     — book an appointment
  GET  /list     — list user's appointments
  DELETE /<id>   — cancel an appointment
"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..extensions import db
from ..models.appointment import Appointment
from ..utils.helpers import api_response

booking_bp = Blueprint("booking", __name__)


@booking_bp.post("/book")
@jwt_required()
def book():
    user_id = int(get_jwt_identity())
    data    = request.get_json(silent=True) or {}

    doctor_name = (data.get("doctor_name") or "").strip()
    date        = (data.get("date")        or "").strip()
    time        = (data.get("time")        or "").strip()
    speciality  = (data.get("speciality")  or "").strip()
    notes       = (data.get("notes")       or "").strip()

    if not doctor_name:
        return api_response(status=400, error="doctor_name is required.")
    if not date:
        return api_response(status=400, error="date is required.")
    if not time:
        return api_response(status=400, error="time is required.")

    appt = Appointment(
        user_id=user_id,
        doctor_name=doctor_name,
        speciality=speciality,
        date=date,
        time=time,
        notes=notes,
    )
    db.session.add(appt)
    db.session.commit()

    return api_response(
        data={"appointment": appt.to_dict()},
        message="Appointment booked successfully.",
        status=201,
    )


@booking_bp.get("/list")
@jwt_required()
def list_appointments():
    user_id = int(get_jwt_identity())
    appts   = (
        Appointment.query
        .filter_by(user_id=user_id)
        .order_by(Appointment.date.asc())
        .all()
    )
    return api_response(data={"appointments": [a.to_dict() for a in appts]})


@booking_bp.delete("/<int:appt_id>")
@jwt_required()
def cancel(appt_id):
    user_id = int(get_jwt_identity())
    appt    = Appointment.query.filter_by(id=appt_id, user_id=user_id).first()
    if not appt:
        return api_response(status=404, error="Appointment not found.")
    appt.status = "cancelled"
    db.session.commit()
    return api_response(message="Appointment cancelled.")
