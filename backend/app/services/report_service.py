"""
PDF Report Service — generates a downloadable health report using ReportLab.
"""
import os
from datetime import datetime
from flask import current_app
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER


# ── Brand colours
NAVY   = colors.HexColor("#0a1628")
BLUE   = colors.HexColor("#0077ff")
CYAN   = colors.HexColor("#00b4d8")
GREEN  = colors.HexColor("#00c853")
AMBER  = colors.HexColor("#ff9800")
RED    = colors.HexColor("#f44336")
LIGHT  = colors.HexColor("#f0f4ff")
MUTED  = colors.HexColor("#546e7a")


def _risk_color(score: float):
    if score < 25:  return GREEN
    if score < 50:  return CYAN
    if score < 70:  return AMBER
    return RED


def _risk_label(score: float) -> str:
    if score < 25:  return "Very Low"
    if score < 50:  return "Low"
    if score < 70:  return "Moderate"
    if score < 85:  return "High"
    return "Very High"


def generate_pdf(username: str, prediction_data: dict) -> str:
    """
    Generate PDF report and save to reports/ directory.

    Returns the absolute file path.
    """
    reports_dir = current_app.config["REPORTS_DIR"]
    os.makedirs(reports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename  = f"medisense_report_{username}_{timestamp}.pdf"
    filepath  = os.path.join(reports_dir, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()
    story  = []

    # ── Header
    header_style = ParagraphStyle(
        "Header", fontSize=22, textColor=NAVY,
        fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=4
    )
    sub_style = ParagraphStyle(
        "Sub", fontSize=11, textColor=MUTED,
        fontName="Helvetica", alignment=TA_CENTER, spaceAfter=16
    )
    body_style = ParagraphStyle(
        "Body", fontSize=10, textColor=colors.black,
        fontName="Helvetica", leading=15, spaceAfter=6
    )
    section_style = ParagraphStyle(
        "Section", fontSize=13, textColor=BLUE,
        fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=6
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer", fontSize=8, textColor=MUTED,
        fontName="Helvetica-Oblique", alignment=TA_CENTER, spaceBefore=20
    )

    story.append(Paragraph("⚕ MediSense AI", header_style))
    story.append(Paragraph("Personalised Health Risk Assessment Report", sub_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=BLUE))
    story.append(Spacer(1, 0.4*cm))

    # ── Patient info
    story.append(Paragraph("Patient Information", section_style))
    generated_at = datetime.now().strftime("%d %B %Y, %H:%M")
    info_data = [
        ["Patient Name", username],
        ["Report Generated", generated_at],
        ["Report ID",  f"MSR-{datetime.now().strftime('%Y%m%d%H%M%S')}"],
    ]
    info_table = Table(info_data, colWidths=[5*cm, 12*cm])
    info_table.setStyle(TableStyle([
        ("FONTNAME",    (0,0), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,0), (-1,-1), 10),
        ("FONTNAME",    (0,0), (0,-1),  "Helvetica-Bold"),
        ("TEXTCOLOR",   (0,0), (0,-1),  NAVY),
        ("BACKGROUND",  (0,0), (-1,-1), LIGHT),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [LIGHT, colors.white]),
        ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#dee2e6")),
        ("PADDING",     (0,0), (-1,-1), 6),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.4*cm))

    # ── Risk Scores
    story.append(Paragraph("Disease Risk Summary", section_style))
    scores = prediction_data.get("scores", {})
    risk_data = [["Disease", "Risk Score (%)", "Risk Level"]]
    for disease in ["diabetes", "heart", "liver", "kidney"]:
        score = scores.get(disease, 0)
        label = _risk_label(score)
        risk_data.append([disease.title() + " Disease", f"{score:.1f}%", label])

    risk_table = Table(risk_data, colWidths=[6*cm, 5*cm, 6*cm])
    risk_style = [
        ("BACKGROUND",  (0,0), (-1,0),  NAVY),
        ("TEXTCOLOR",   (0,0), (-1,0),  colors.white),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 10),
        ("ALIGN",       (0,0), (-1,-1), "CENTER"),
        ("GRID",        (0,0), (-1,-1), 0.3, colors.HexColor("#dee2e6")),
        ("PADDING",     (0,0), (-1,-1), 8),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [LIGHT, colors.white]),
    ]
    # Colour-code risk level cells
    for i, disease in enumerate(["diabetes", "heart", "liver", "kidney"], start=1):
        score = scores.get(disease, 0)
        rc = _risk_color(score)
        risk_style.append(("TEXTCOLOR", (2, i), (2, i), rc))
        risk_style.append(("FONTNAME",  (2, i), (2, i), "Helvetica-Bold"))

    risk_table.setStyle(TableStyle(risk_style))
    story.append(risk_table)
    story.append(Spacer(1, 0.4*cm))

    # ── SHAP Top Factors
    story.append(Paragraph("Key Contributing Health Factors", section_style))
    shap = prediction_data.get("shap", {})
    for disease in ["diabetes", "heart", "liver", "kidney"]:
        factors = shap.get(disease, {}).get("top_factors", [])
        impacts = shap.get(disease, {}).get("impact", [])
        if factors:
            pairs = ", ".join(f"{f} ({'+' if v>=0 else ''}{v:.2f})" for f, v in zip(factors, impacts))
            story.append(Paragraph(
                f"<b>{disease.title()}:</b> {pairs}", body_style
            ))

    story.append(Spacer(1, 0.4*cm))

    # ── Gemini AI Explanation
    story.append(Paragraph("AI Health Explanation & Recommendations", section_style))
    ai_text = prediction_data.get("ai_explanation", "No AI explanation available.")
    for para in ai_text.split("\n"):
        para = para.strip()
        if para:
            story.append(Paragraph(para, body_style))

    story.append(Spacer(1, 0.6*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=MUTED))

    # ── Disclaimer
    story.append(Paragraph(
        "⚠ DISCLAIMER: This report is generated by an AI risk estimation system and does NOT "
        "constitute a medical diagnosis. Always consult a qualified healthcare professional "
        "before making any health decisions. MediSense AI is a screening tool only.",
        disclaimer_style
    ))

    doc.build(story)
    return filepath
