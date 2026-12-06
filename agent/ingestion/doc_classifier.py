"""
ingestion/doc_classifier.py
Classifie un document PDF : CPS ou BROCHURE.
"""
from pathlib import Path
from typing import Literal
from .pdf_reader import read_pdf

CPS_KEYWORDS = [
    "cahier des prescriptions", "cahier des charges", "prescriptions spéciales",
    "spécifications techniques", "soumissionnaire", "marché public",
    "appel d'offres", "maître d'ouvrage", "candidat", "offre technique",
    "lot n°", "bordereau", "variante", "règlement de consultation",
]

BROCHURE_KEYWORDS = [
    "brochure", "catalogue", "fiche technique", "caractéristiques techniques",
    "datasheet", "manuel", "notice technique", "dimensions", "poids",
    "alimentation", "certification", "référence produit",
]


def classify_document(path) -> Literal["CPS", "BROCHURE", "UNKNOWN"]:
    """Classifie un PDF en CPS, BROCHURE ou UNKNOWN."""
    path = Path(path)
    name_lower = path.stem.lower().replace(" ", "").replace("_", "").replace("-", "")

    cps_hints    = ["cps", "cahier", "prescriptions", "specification", "specs"]
    bro_hints    = ["brochure", "catalogue", "fiche", "datasheet", "manuel",
                    "notice", "annexe", "dossier", "kiro", "grifols"]

    for h in cps_hints:
        if h in name_lower:
            return "CPS"
    for h in bro_hints:
        if h in name_lower:
            return "BROCHURE"

    try:
        pages = read_pdf(path)[:5]
        text  = " ".join(p["text"].lower() for p in pages)
        cps_score = sum(1 for kw in CPS_KEYWORDS    if kw in text)
        bro_score = sum(1 for kw in BROCHURE_KEYWORDS if kw in text)
        if cps_score > bro_score and cps_score >= 2:
            return "CPS"
        if bro_score >= 1:
            return "BROCHURE"
    except Exception:
        pass

    return "UNKNOWN"
