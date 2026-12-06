"""
cps/section_detector.py
Détecte automatiquement les sections techniques dans un CPS via Gemini.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from agent.llm import call_gemini


SYSTEM_PROMPT = """Tu es un expert en analyse de documents d'appels d'offres publics.
On te donne le texte complet d'un CPS (Cahier des Prescriptions Spéciales) page par page.
Ton rôle est d'identifier la structure du document et de repérer les pages techniques.

Réponds UNIQUEMENT en JSON avec cette structure :
{
  "sections": [
    {"name": "...", "type": "admin|legal|technique|livraison|autre", "pages_start": 1, "pages_end": 5}
  ],
  "technical_pages": [11, 12, 13, 14, 15],
  "summary": "..."
}
"""


def detect_sections(pages: list) -> dict:
    """
    Détecte les sections du CPS et retourne les pages techniques.
    Args: pages — liste de dicts {"page_num": int, "text": str}
    """
    # Préparer un résumé compact (max ~8000 chars)
    excerpt = ""
    for p in pages:
        if p["char_count"] > 30:
            excerpt += f"\n--- PAGE {p['page_num']} ---\n{p['text'][:400]}"
        if len(excerpt) > 8000:
            break

    try:
        return call_gemini(
            system_prompt=SYSTEM_PROMPT,
            user_content=f"Voici le CPS :\n{excerpt}",
            json_mode=True,
            timeout=30
        )
    except Exception as e:
        # Fallback : toutes les pages non vides sont considérées techniques
        tech_pages = [p["page_num"] for p in pages if p["char_count"] > 100]
        return {
            "sections": [{"name": "Document complet", "type": "technique",
                          "pages_start": 1, "pages_end": len(pages)}],
            "technical_pages": tech_pages,
            "summary": f"Détection automatique (Gemini indisponible) : {e}"
        }
