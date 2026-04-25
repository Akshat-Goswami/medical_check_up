"""
Auth Blueprint — /api/auth
  POST /signup
  POST /login
  GET  /me
  POST /logout
"""
from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from ..extensions import db, bcrypt
from ..models.user import User
from ..utils.validators import validate_email, validate_password, validate_username
from ..utils.helpers import api_response

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/signup")
def signup():
    data = request.get_json(silent=True) or {}

    username = (data.get("username") or "").strip()
    email    = (data.get("email")    or "").strip().lower()
    password =  data.get("password") or ""

    # ── Validate
    ok, msg = validate_username(username)
    if not ok:
        return api_response(status=400, error=msg)

    ok, msg = validate_email(email)
    if not ok:
        return api_response(status=400, error=msg)

    ok, msg = validate_password(password)
    if not ok:
        return api_response(status=400, error=msg)

    # ── Check uniqueness
    if User.query.filter_by(email=email).first():
        return api_response(status=409, error="An account with this email already exists.")
    if User.query.filter_by(username=username).first():
        return api_response(status=409, error="Username is already taken.")

    # ── Create user — hash password, NEVER store plaintext
    hashed = bcrypt.generate_password_hash(password).decode("utf-8")
    user = User(username=username, email=email, password_hash=hashed)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return api_response(
        data={"token": token, "user": user.to_dict()},
        message="Account created successfully.",
        status=201,
    )


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email    = (data.get("email")    or "").strip().lower()
    password =  data.get("password") or ""

    if not email or not password:
        return api_response(status=400, error="Email and password are required.")

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password_hash, password):
        return api_response(status=401, error="Invalid email or password.")

    token = create_access_token(identity=str(user.id))
    return api_response(
        data={"token": token, "user": user.to_dict()},
        message="Login successful.",
    )


@auth_bp.get("/me")
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    return api_response(data={"user": user.to_dict()})


@auth_bp.post("/logout")
@jwt_required()
def logout():
    return api_response(message="Logged out successfully.")
