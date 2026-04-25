"""
Gemini AI Service — calls Google Gemini API to generate
plain-language explanations and lifestyle recommendations.
"""
import json
import google.generativeai as genai
from flask import current_app


def _get_client():
    api_key = current_app.config.get("GEMINI_API_KEY", "")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-pro")


def generate_explanation(scores: dict, top_factors: dict, user_data: dict) -> str:
    """
    Ask Gemini to explain the prediction results in simple language.

    Args:
        scores      : {"diabetes": 22.0, "heart": 61.0, ...}
        top_factors : {"kidney": ["Creatinine", "Haemoglobin", ...], ...}
        user_data   : raw form input dict (age, bmi, etc.)

    Returns:
        Plain-text AI explanation string.
    """
    model = _get_client()
    if model is None:
        return _fallback_explanation(scores, top_factors)

    prompt = f"""
You are a compassionate medical AI assistant. A patient has received the following
disease risk scores from a machine-learning screening tool:

- Diabetes Risk:      {scores.get('diabetes', 0):.1f}%
- Heart Disease Risk: {scores.get('heart', 0):.1f}%
- Liver Disease Risk: {scores.get('liver', 0):.1f}%
- Kidney Disease Risk:{scores.get('kidney', 0):.1f}%

Key contributing health factors identified by the AI:
{json.dumps(top_factors, indent=2)}

Patient profile summary:
- Age: {user_data.get('age', 'unknown')}
- BMI: {user_data.get('bmi', 'unknown')}
- Blood Glucose: {user_data.get('glucose', 'unknown')} mg/dL
- Blood Pressure: {user_data.get('systolic_bp', 'unknown')}/{user_data.get('diastolic_bp', 'unknown')} mmHg
- Creatinine: {user_data.get('creatinine', 'unknown')} mg/dL

Please:
1. Explain the results in simple, non-technical language (2-3 sentences).
2. Identify the top health concerns the patient should focus on.
3. Give 3–4 specific, actionable lifestyle recommendations.
4. End with a note reminding them this is a screening tool, not a diagnosis.

Keep the tone warm, clear, and encouraging. Maximum 180 words.

IMPORTANT DISCLAIMER: This system provides risk estimation only, not medical diagnosis.
Always recommend consulting a qualified healthcare professional.
"""

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        current_app.logger.error(f"Gemini API error: {e}")
        return _fallback_explanation(scores, top_factors)


def _fallback_explanation(scores: dict, top_factors: dict) -> str:
    """Used when Gemini API key is not set or API call fails."""
    concerns = []
    if scores.get("kidney", 0) >= 70:
        concerns.append("kidney function (elevated creatinine/urea detected)")
    if scores.get("heart", 0) >= 50:
        concerns.append("cardiovascular health (high LDL or blood pressure)")
    if scores.get("diabetes", 0) >= 50:
        concerns.append("blood sugar regulation (elevated glucose/HbA1c)")
    if scores.get("liver", 0) >= 50:
        concerns.append("liver health (elevated liver enzymes)")

    if not concerns:
        concerns_text = "Your overall risk profile appears favourable."
    else:
        concerns_text = "Key areas of concern: " + ", ".join(concerns) + "."

    return (
        f"Based on your health metrics, your risk scores are: "
        f"Diabetes {scores.get('diabetes',0):.0f}%, "
        f"Heart Disease {scores.get('heart',0):.0f}%, "
        f"Liver {scores.get('liver',0):.0f}%, "
        f"Kidney {scores.get('kidney',0):.0f}%. "
        f"{concerns_text} "
        f"Recommendations: maintain a balanced diet, exercise 30 minutes daily, "
        f"stay hydrated, and schedule regular check-ups with your doctor. "
        f"⚠ This is a risk estimation tool only — not a medical diagnosis. "
        f"Please consult a qualified healthcare professional."
    )
