"""
cps/req_normalizer.py
Normalise les exigences : extrait concepts, valeurs numériques, unités.
"""
import re
from typing import List, Dict

UNIT_PATTERNS = [
    (r"(\d+[.,]?\d*)\s*(mm|cm|m)\b",            "dimension"),
    (r"(\d+[.,]?\d*)\s*(kg|g|t)\b",             "poids"),
    (r"(\d+[.,]?\d*)\s*(kw|kva|w|va)\b",        "puissance"),
    (r"(\d+[.,]?\d*)\s*(mhz|ghz|hz)\b",         "frequence"),
    (r"(\d+[.,]?\d*)\s*(v|kv)\b",               "tension"),
    (r"(\d+[.,]?\d*)\s*(°c|celsius|kelvin)\b",  "temperature"),
    (r"(\d+[.,]?\d*)\s*(db|dba)\b",             "bruit"),
    (r"(\d+[.,]?\d*)\s*(l|ml|cl)\b",            "volume"),
    (r"(\d+[.,]?\d*)\s*(mois|ans|an|jours?)\b", "duree"),
    (r"(\d+[.,]?\d*)\s*%",                        "pourcentage"),
]

COMPARISON_KEYWORDS = {
    "maximum": "<=", "maximal": "<=", "au plus": "<=", "inférieur": "<=",
    "minimum": ">=", "minimal": ">=", "au moins": ">=", "supérieur": ">=",
    "égal": "=",   "exactement": "=",
}


def normalize_requirement(req: Dict) -> Dict:
    """Enrichit un requirement avec ses valeurs numériques et concepts extraits."""
    text = req.get("text", "").lower()

    # Extraire valeurs numériques
    numeric_values = []
    for pattern, unit_type in UNIT_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for val, unit in matches:
            numeric_values.append({
                "value": float(val.replace(",", ".")),
                "unit": unit,
                "type": unit_type,
            })

    # Détecter comparaison attendue
    comparison = None
    for kw, op in COMPARISON_KEYWORDS.items():
        if kw in text:
            comparison = op
            break

    # Détecter négation
    has_negation = any(kw in text for kw in [
        "ne doit pas", "ne pas", "sans", "interdit", "exclu", "aucun"
    ])

    req["numeric_values"] = numeric_values
    req["comparison"]     = comparison
    req["has_negation"]   = has_negation
    return req


def normalize_all(requirements: List[Dict]) -> List[Dict]:
    return [normalize_requirement(r) for r in requirements]
