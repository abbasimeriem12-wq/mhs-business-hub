"""
verification/evidence_validator.py
Valide si une preuve répond réellement à une exigence via Gemini.
"""
import json
import sys
from pathlib import Path
from typing import Dict, List
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from agent.llm import call_gemini


SYSTEM_PROMPT = """Tu es un expert en conformité technique pour les appels d'offres.
On te donne une exigence technique et un extrait de document technique.
Évalue si l'extrait répond à l'exigence.

Réponds UNIQUEMENT en JSON :
{
  "answers": true,
  "confidence": 0.85,
  "evidence_excerpt": "citation exacte du texte qui prouve la conformité",
  "explanation": "explication courte",
  "has_negation_conflict": false
}
"""


def validate_evidence(requirement: Dict, candidate: Dict) -> Dict:
    """
    Valide si un chunk candidat répond à une exigence.
    """
    req_text   = requirement.get("text", "")
    chunk_text = candidate.get("text", "")
    has_neg    = requirement.get("has_negation", False)

    prompt = f"""Exigence CPS :
{req_text}

Extrait du document technique ({candidate.get('doc_name', '?')}, page {candidate.get('page_num', '?')}):
{chunk_text[:1000]}

L'exigence contient-elle une négation ? {"Oui" if has_neg else "Non"}

L'extrait répond-il à l'exigence ?"""

    try:
        result = call_gemini(
            system_prompt=SYSTEM_PROMPT,
            user_content=prompt,
            json_mode=True
        )
        result["doc_name"]   = candidate.get("doc_name")
        result["page_num"]   = candidate.get("page_num")
        result["chunk_text"] = chunk_text
        return result
    except Exception as e:
        return {
            "answers": False, "confidence": 0.0,
            "evidence_excerpt": "", "explanation": str(e),
            "has_negation_conflict": False,
            "doc_name":  candidate.get("doc_name"),
            "page_num":  candidate.get("page_num"),
        }


def validate_all_candidates(requirement: Dict, candidates: List[Dict]) -> List[Dict]:
    """Valide tous les candidats et retourne ceux qui répondent à l'exigence."""
    valid = []
    for c in candidates:
        result = validate_evidence(requirement, c)
        if result.get("answers") and result.get("confidence", 0) >= 0.5:
            valid.append(result)
    return valid
