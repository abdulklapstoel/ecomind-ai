"""
PDF Export functionality for EcoMind AI
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO
import datetime

def create_action_plan_pdf(plan_text, user_name, age, focus_areas, timestamp):
    """
    Create a PDF for an action plan.

    Args:
        plan_text: The action plan text
        user_name: User's name
        age: User's age
        focus_areas: List of focus areas
        timestamp: Timestamp string

    Returns:
        PDF bytes
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.HexColor('#166534')
    )

    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=20,
        textColor=colors.HexColor('#166534')
    )

    normal_style = styles['Normal']
    normal_style.fontSize = 12
    normal_style.leading = 16

    story = []

    # Title
    story.append(Paragraph("EcoMind AI - Persoonlijk Actieplan", title_style))
    story.append(Spacer(1, 12))

    # User info
    story.append(Paragraph(f"Naam: {user_name}", normal_style))
    story.append(Paragraph(f"Leeftijd: {age} jaar", normal_style))
    story.append(Paragraph(f"Focus gebieden: {', '.join(focus_areas) if focus_areas else 'Algemeen'}", normal_style))
    story.append(Paragraph(f"Gegenereerd op: {timestamp}", normal_style))
    story.append(Spacer(1, 20))

    # Content
    story.append(Paragraph("Jouw Persoonlijke Duurzaamheids Actieplan", subtitle_style))
    story.append(Spacer(1, 12))

    # Split plan into paragraphs
    paragraphs = plan_text.split('\n\n')
    for para in paragraphs:
        if para.strip():
            story.append(Paragraph(para.strip(), normal_style))
            story.append(Spacer(1, 8))

    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("Gegenereerd door EcoMind AI - Jouw duurzaamheids coach", styles['Italic']))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def create_impact_report_pdf(score, categories, analysis, details, timestamp):
    """
    Create a PDF for an impact analysis report.

    Args:
        score: Overall eco score (0-10)
        categories: Dict of category scores
        analysis: Analysis text
        details: Dict with transport, food, energy, waste details
        timestamp: Timestamp string

    Returns:
        PDF bytes
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()

    # Defensive typing
    try:
        score_val = float(score)
    except (TypeError, ValueError):
        score_val = 0.0

    if not isinstance(categories, dict):
        categories = {}

    if not isinstance(details, dict):
        details = {}

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.HexColor('#166534')
    )

    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=20,
        textColor=colors.HexColor('#166534')
    )

    normal_style = styles['Normal']
    normal_style.fontSize = 12
    normal_style.leading = 16

    story = []

    # Title
    story.append(Paragraph("EcoMind AI - Impact Analyse Rapport", title_style))
    story.append(Spacer(1, 12))

    # Score
    score_color = colors.HexColor('#16a34a') if score_val >= 7 else colors.HexColor('#eab308') if score_val >= 5 else colors.HexColor('#f59e0b')
    display_score = round(score_val, 1) if isinstance(score_val, float) else score
    story.append(Paragraph(f"Uw Eco Score: <font color='{score_color.hexval()}'>{display_score}/10</font>", subtitle_style))
    story.append(Spacer(1, 12))

    # Timestamp
    story.append(Paragraph(f"Rapport datum: {timestamp}", normal_style))
    story.append(Spacer(1, 20))

    # Category scores
    if categories:
        story.append(Paragraph("Scores per categorie:", subtitle_style))
        story.append(Spacer(1, 10))

        # Create table data
        table_data = [['Categorie', 'Score']]
        for cat, scr in categories.items():
            table_data.append([cat, f"{scr}/10"])

        # Create table
        table = Table(table_data, colWidths=[3*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f0fdf4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb'))
        ]))
        story.append(table)
        story.append(Spacer(1, 20))

    # Analysis
    if analysis:
        story.append(Paragraph("Analyse:", subtitle_style))
        story.append(Spacer(1, 10))
        story.append(Paragraph(analysis, normal_style))
        story.append(Spacer(1, 20))

    # Details
    if details:
        story.append(Paragraph("Uw antwoorden:", subtitle_style))
        story.append(Spacer(1, 10))

        for key, value in details.items():
            if value:
                story.append(Paragraph(f"<b>{key.title()}:</b> {value}", normal_style))
                story.append(Spacer(1, 6))

    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("Gegenereerd door EcoMind AI - Jouw duurzaamheids coach", styles['Italic']))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()