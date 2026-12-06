"""
verification/numeric_comparator.py
Compare des valeurs numériques avec unités et opérateurs.
"""
import re
from typing import Optional, Tuple


UNIT_CONVERSIONS = {
    # longueur -> mm
    "mm": 1, "cm": 10, "m": 1000,
    # masse -> g
    "g": 1, "kg": 1000, "t": 1_000_000,
    # puissance -> w
    "w": 1, "kw": 1000, "kva": 1000,
}


def extract_numeric(text: str) -> Optional[Tuple[float, str]]:
    """Extrait la première valeur numérique et son unité d'un texte."""
    pattern = r"(\d+[.,]?\d*)\s*([a-zA-Z]+)?"
    match = re.search(pattern, text.replace(",", "."))
    if match:
        val  = float(match.group(1))
        unit = (match.group(2) or "").lower()
        return val, unit
    return None


def compare_values(cps_text: str, doc_text: str, comparison: Optional[str]) -> str:
    """
    Compare une valeur du CPS avec celle trouvée dans le document.
    Returns: "CONFORME" | "NON_CONFORME" | "INCERTAIN"
    """
    cps_val = extract_numeric(cps_text)
    doc_val = extract_numeric(doc_text)

    if not cps_val or not doc_val or not isinstance(cps_val, (tuple, list)) or not isinstance(doc_val, (tuple, list)) or len(cps_val) < 2 or len(doc_val) < 2:
        return "INCERTAIN"

    c_val, c_unit = cps_val[0], cps_val[1]
    d_val, d_unit = doc_val[0], doc_val[1]

    # Conversion si même famille d'unité
    if c_unit in UNIT_CONVERSIONS and d_unit in UNIT_CONVERSIONS:
        c_val = c_val * UNIT_CONVERSIONS[c_unit]
        d_val = d_val * UNIT_CONVERSIONS[d_unit]

    op = comparison or "="
    if op == "<=" :
        return "CONFORME" if d_val <= c_val else "NON_CONFORME"
    elif op == ">=":
        return "CONFORME" if d_val >= c_val else "NON_CONFORME"
    elif op == "=" :
        return "CONFORME" if abs(d_val - c_val) / max(c_val, 0.001) < 0.05 else "NON_CONFORME"
    return "INCERTAIN"
