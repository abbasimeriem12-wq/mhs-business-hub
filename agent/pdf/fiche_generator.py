"""
pdf/fiche_generator.py
Génère la fiche descriptive PDF professionnelle.
"""
import os
from pathlib import Path
from datetime import datetime
from typing import Dict

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    )
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

STATUS_COLORS = {
    "CONFORME":              "#27ae60",
    "PARTIELLEMENT_CONFORME":"#f39c12",
    "NON_CONFORME":          "#e74c3c",
    "NON_DOCUMENTE":         "#95a5a6",
}

STATUS_LABELS = {
    "CONFORME":              "✓ Conforme",
    "PARTIELLEMENT_CONFORME":"⚠ Part. conforme",
    "NON_CONFORME":          "✗ Non conforme",
    "NON_DOCUMENTE":         "— Non documenté",
}


def generate_pdf(analysis_data: Dict, output_path: str) -> str:
    print(f"[PDF] Génération du rapport : {output_path}")
    """
    Génère la fiche descriptive PDF.
    Args:
        analysis_data: résultat complet du pipeline
        output_path:   chemin de sortie du PDF
    Returns: chemin absolu du PDF généré
    """
    if not REPORTLAB_OK:
        raise ImportError("reportlab n'est pas installé. Lancez : pip install reportlab")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(output_path), pagesize=A4,
        leftMargin=1.5*cm, rightMargin=1.5*cm,
        topMargin=1.5*cm,  bottomMargin=1.5*cm
    )

    styles = getSampleStyleSheet()
    story  = []

    # ─── En-tête ────────────────────────────────────────────
    title_style = ParagraphStyle(
        "Title", parent=styles["Heading1"],
        fontSize=14, spaceAfter=4,
        textColor=colors.HexColor("#1a2a4a"),
        alignment=1
    )
    sub_style = ParagraphStyle(
        "Sub", parent=styles["Normal"],
        fontSize=9, textColor=colors.grey, alignment=1
    )

    story.append(Paragraph("FICHE DESCRIPTIVE DU MATÉRIEL PROPOSÉ", title_style))
    story.append(Paragraph(f"Générée le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", sub_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#1a2a4a")))
    story.append(Spacer(1, 0.4*cm))

    # ─── Partie 1 : Identification ──────────────────────────
    meta = analysis_data.get("metadata", {})
    section_style = ParagraphStyle(
        "Section", parent=styles["Heading2"],
        fontSize=11, textColor=colors.HexColor("#1a2a4a"),
        spaceBefore=8, spaceAfter=4
    )
    story.append(Paragraph("I. Identification", section_style))

    id_data = [
        ["Appel d'offres",  meta.get("numero_ao",    "Non renseigné")],
        ["Maître d'ouvrage",meta.get("maitre_ouvrage","Non renseigné")],
        ["Lot",              meta.get("lot",           "Non renseigné")],
        ["Article",          meta.get("article",       "Non renseigné")],
        ["Objet",            meta.get("objet",         "Non renseigné")],
        ["Concurrent",       meta.get("concurrent",    "Non renseigné")],
        ["Marque",           meta.get("marque",        "Non renseigné")],
        ["Modèle",           meta.get("modele",        "Non renseigné")],
        ["Référence",        meta.get("reference",     "Non renseigné")],
        ["Origine",          meta.get("origine",       "Non renseigné")],
        ["Fabricant",        meta.get("fabricant",     "Non renseigné")],
        ["Distributeur",     meta.get("distributeur",  "Non renseigné")],
    ]

    id_table = Table(id_data, colWidths=[4*cm, 13*cm])
    id_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#f0f4f8")),
        ("FONTNAME",   (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTSIZE",   (0,0), (-1,-1), 8),
        ("GRID",       (0,0), (-1,-1), 0.5, colors.HexColor("#dde3ea")),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [colors.white, colors.HexColor("#f9fbfc")]),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING",(0,0), (-1,-1), 6),
        ("RIGHTPADDING",(0,0),(-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
    ]))
    story.append(id_table)
    story.append(Spacer(1, 0.5*cm))

    # ─── Partie 2 : Tableau de conformité ──────────────────
    story.append(Paragraph("II. Tableau de conformité technique", section_style))

    req_rows = [[
        Paragraph("<b>N°</b>", styles["Normal"]),
        Paragraph("<b>Exigence technique (CPS)</b>", styles["Normal"]),
        Paragraph("<b>Réponse / Caractéristique proposée</b>", styles["Normal"]),
        Paragraph("<b>Statut</b>", styles["Normal"]),
        Paragraph("<b>Source</b>", styles["Normal"]),
    ]]

    cell_style = ParagraphStyle("Cell", parent=styles["Normal"], fontSize=7.5, leading=10)

    requirements = analysis_data.get("requirements", [])
    for req in requirements:
        status    = req.get("status",   "NON_DOCUMENTE")
        evidences = req.get("evidences", [])
        source_str = ""
        if evidences:
            ev = evidences[0]
            source_str = f"{ev.get('document','?')}\np.{ev.get('page','?')}"

        row = [
            Paragraph(req.get("id", ""), cell_style),
            Paragraph(req.get("requirement_text", req.get("text",""))[:250], cell_style),
            Paragraph(req.get("response_text", "Non documenté dans les documents techniques fournis.")[:300], cell_style),
            Paragraph(STATUS_LABELS.get(status, status), cell_style),
            Paragraph(source_str, cell_style),
        ]
        req_rows.append(row)

    req_table = Table(req_rows, colWidths=[1.2*cm, 4.5*cm, 5.5*cm, 2.5*cm, 3.3*cm])
    req_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), colors.HexColor("#1a2a4a")),
        ("TEXTCOLOR",    (0,0), (-1,0), colors.white),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE",     (0,0), (-1,-1), 7.5),
        ("GRID",         (0,0), (-1,-1), 0.4, colors.HexColor("#dde3ea")),
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",  (0,0), (-1,-1), 4),
        ("RIGHTPADDING", (0,0), (-1,-1), 4),
        ("TOPPADDING",   (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",(0,0), (-1,-1), 4),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [colors.white, colors.HexColor("#f9fbfc")]),
    ]))
    story.append(req_table)
    story.append(Spacer(1, 0.5*cm))

    # ─── Résumé de conformité ────────────────────────────────
    story.append(Paragraph("III. Résumé", section_style))
    counts = {s: 0 for s in STATUS_COLORS}
    for req in requirements:
        s = req.get("status", "NON_DOCUMENTE")
        counts[s] = counts.get(s, 0) + 1

    summary_text = (
        f"✓ {counts['CONFORME']} conformes  |  "
        f"⚠ {counts['PARTIELLEMENT_CONFORME']} partiellement conformes  |  "
        f"✗ {counts['NON_CONFORME']} non conformes  |  "
        f"— {counts['NON_DOCUMENTE']} non documentées  |  "
        f"Total : {len(requirements)} exigences"
    )
    story.append(Paragraph(summary_text, styles["Normal"]))

    doc.build(story)
    return str(output_path)
