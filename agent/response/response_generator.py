"""
response/response_generator.py
Génère la réponse technique professionnelle via Gemini,
en se basant UNIQUEMENT sur les preuves documentaires.
"""
import sys
from pathlib import Path
from typing import Dict, List
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from agent.llm import call_gemini


SYSTEM_PROMPT = """Tu es un rédacteur technique expert en réponses aux appels d'offres.
Tu reçois une exigence du CPS et des extraits de documents techniques prouvant la conformité.

RÈGLE ABSOLUE : Tu ne dois JAMAIS inventer une caractéristique.
- Si une preuve existe → reformule-la de façon professionnelle.
- Si aucune preuve → réponds exactement "Non documenté dans les documents techniques fournis."

Réponds UNIQUEMENT en JSON :
{
  "response_text": "réponse technique professionnelle",
  "invented": false
}
"""


def generate_response(requirement: Dict, compliance_result: Dict) -> str:
    """
    Génère la réponse textuelle professionnelle pour une exigence.
    """
    status    = compliance_result.get("status", "NON_DOCUMENTE")
    evidences = compliance_result.get("evidences", [])

    if status == "NON_DOCUMENTE" or not evidences:
        explanation = compliance_result.get("explanation")
        if explanation:
            return explanation
        return "Non documenté dans les documents techniques fournis."

    # Construire le contexte des preuves
    proof_context = ""
    for ev in evidences[:3]:
        proof_context += f"\nDocument : {ev['document']} — Page {ev['page']}\nExtrait : {ev['excerpt']}\n"

    prompt = f"""Exigence CPS : {requirement.get('text', '')}

Preuves documentaires :{proof_context}

Génère une réponse technique professionnelle basée UNIQUEMENT sur ces extraits."""

    try:
        data = call_gemini(
            system_prompt=SYSTEM_PROMPT,
            user_content=prompt,
            json_mode=True
        )
        return data.get("response_text", "Non documenté dans les documents techniques fournis.")
    except Exception:
        # Fallback : utiliser l'extrait directement
        return evidences[0]["excerpt"] if evidences else "Non documenté dans les documents techniques fournis."
