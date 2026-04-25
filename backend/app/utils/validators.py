import re


def validate_email(email: str):
    if not email or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "A valid email address is required."
    return True, ""


def validate_password(password: str):
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    return True, ""


def validate_username(username: str):
    if not username or len(username) < 3:
        return False, "Username must be at least 3 characters."
    return True, ""


def validate_health_inputs(data: dict):
    if not isinstance(data, dict) or not data:
        return False, "Health inputs must be provided as a JSON object."
    return True, ""
