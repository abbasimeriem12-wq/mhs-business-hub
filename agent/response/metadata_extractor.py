"""
response/metadata_extractor.py
Extrait les métadonnées générales depuis le CPS via Gemini.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from agent.llm import call_gemini


SYSTEM_PROMPT = """Tu es un expert en marchés publics.
Analyse le début du CPS et extrait les métadonnées de l'appel d'offres.

Réponds UNIQUEMENT en JSON :
{
  "numero_ao":    "...",
  "lot":          "...",
  "article":      "...",
  "objet":        "...",
  "maitre_ouvrage": "...",
  "concurrent":   "... ou Non renseigné",
  "marque":       "... ou Non renseigné",
  "modele":       "... ou Non renseigné",
  "reference":    "... ou Non renseigné",
  "origine":      "... ou Non renseigné",
  "fabricant":    "... ou Non renseigné",
  "distributeur": "... ou Non renseigné"
}
Remplace les champs inconnus par "Non renseigné" — ne les invente jamais.
"""


def extract_metadata(pages: list) -> dict:
    """Extrait les métadonnées générales depuis les premières pages du CPS."""
    text = "\n".join(
        f"PAGE {p['page_num']}:\n{p['text']}"
        for p in pages[:8]
        if p["char_count"] > 50
    )

    try:
        return call_gemini(
            system_prompt=SYSTEM_PROMPT,
            user_content=f"Début du CPS :\n{text[:4000]}",
            json_mode=True,
            timeout=30
        )
    except Exception as e:
        return {
            "numero_ao": "Non renseigné", "lot": "Non renseigné",
            "article": "Non renseigné",   "objet": "Non renseigné",
            "maitre_ouvrage": "Non renseigné", "concurrent": "Non renseigné",
            "marque": "Non renseigné",    "modele": "Non renseigné",
            "reference": "Non renseigné", "origine": "Non renseigné",
            "fabricant": "Non renseigné", "distributeur": "Non renseigné",
            "error": str(e)
        }
