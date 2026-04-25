from flask import jsonify


def api_response(data=None, message="", error=None, status=200):
    payload = {
        "success": error is None,
        "message": message,
    }
    if data is not None:
        payload["data"] = data
    if error is not None:
        payload["error"] = error
    return jsonify(payload), status
