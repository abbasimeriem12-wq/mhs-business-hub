"""
verification/compliance_engine.py
Classifie la conformité de chaque exigence.
"""
from typing import Dict, List
from .numeric_comparator import compare_values


STATUS_CONFORME            = "CONFORME"
STATUS_PARTIELLEMENT       = "PARTIELLEMENT_CONFORME"
STATUS_NON_CONFORME        = "NON_CONFORME"
STATUS_NON_DOCUMENTE       = "NON_DOCUMENTE"


def classify_compliance(requirement: Dict, valid_evidences: List[Dict]) -> Dict:
    """
    Classifie la conformité d'une exigence selon les preuves trouvées.
    """
    if not valid_evidences:
        return {
            "status":      STATUS_NON_DOCUMENTE,
            "explanation": "Aucune preuve trouvée dans les documents fournis.",
            "evidences":   [],
        }

    # Vérification numérique si applicable
    numeric_values = requirement.get("numeric_values", [])
    comparison     = requirement.get("comparison")
    numeric_ok     = True

    if numeric_values and comparison:
        for ev in valid_evidences:
            excerpt = ev.get("evidence_excerpt", "")
            for nv in numeric_values:
                ref_text = f"{nv['value']} {nv['unit']}"
                num_result = compare_values(ref_text, excerpt, comparison)
                if num_result == "NON_CONFORME":
                    numeric_ok = False
                    break

    # Conflits de négation
    has_conflict = any(ev.get("has_negation_conflict") for ev in valid_evidences)

    # Score de confiance moyen
    avg_confidence = sum(ev.get("confidence", 0) for ev in valid_evidences) / len(valid_evidences)

    if has_conflict:
        status = STATUS_NON_CONFORME
    elif not numeric_ok:
        status = STATUS_NON_CONFORME
    elif avg_confidence >= 0.8:
        status = STATUS_CONFORME
    elif avg_confidence >= 0.5:
        status = STATUS_PARTIELLEMENT
    else:
        status = STATUS_NON_DOCUMENTE

    return {
        "status":      status,
        "confidence":  avg_confidence,
        "explanation": valid_evidences[0].get("explanation", "") if valid_evidences else "",
        "evidences": [
            {
                "document": ev["doc_name"],
                "page":     ev["page_num"],
                "excerpt":  ev.get("evidence_excerpt", ev.get("chunk_text", "")[:300]),
            }
            for ev in valid_evidences
        ],
    }
