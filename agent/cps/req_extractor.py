"""
cps/req_extractor.py
Extrait les exigences techniques atomiques du CPS via Gemini.
"""
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from agent.llm import call_gemini


SYSTEM_PROMPT = """Tu es un expert en appels d'offres techniques (biomédical, hospitalier, industriel).
On te donne des pages techniques d'un CPS.
Extrais TOUTES les exigences techniques sous forme atomique (une seule exigence par entrée).

Règles :
- Si une clause contient 5 exigences différentes, crée 5 entrées.
- Conserve les valeurs numériques exactes (dimensions, puissances, quantités, délais).
- Ne reformule pas, conserve le sens exact.
- Ignore les clauses purement administratives ou juridiques.

Réponds UNIQUEMENT en JSON :
{
  "requirements": [
    {
      "id": "REQ-001",
      "text": "texte exact ou reformulation atomique de l'exigence",
      "original_clause": "texte original extrait du CPS",
      "cps_page": 12,
      "section": "Spécifications techniques",
      "has_numeric_value": true,
      "keywords": ["dimension", "hauteur", "mm"]
    }
  ]
}
"""


def extract_requirements(pages: list, technical_page_nums: list) -> list:
    """
    Extrait les exigences techniques des pages identifiées comme techniques.
    Returns: liste de dicts requirement
    """
    # Filtrer seulement les pages techniques
    tech_pages = [p for p in pages if p["page_num"] in technical_page_nums]

    if not tech_pages:
        tech_pages = pages  # fallback

    all_requirements = []
    req_counter = 1

    # Traiter par blocs de 10 pages pour ne pas dépasser le contexte
    chunk_size = 10
    for i in range(0, len(tech_pages), chunk_size):
        chunk = tech_pages[i:i+chunk_size]
        text = ""
        for p in chunk:
            if p["char_count"] > 50:
                text += f"\n=== PAGE {p['page_num']} ===\n{p['text']}"

        if not text.strip():
            continue

        try:
            data = call_gemini(
                system_prompt=SYSTEM_PROMPT,
                user_content=f"Pages techniques du CPS :\n{text}",
                json_mode=True,
                timeout=30
            )
            reqs = data.get("requirements", [])

            # Renuméroter en séquence globale
            for r in reqs:
                r["id"] = f"REQ-{req_counter:03d}"
                req_counter += 1
                all_requirements.append(r)

        except Exception as e:
            print(f"[req_extractor] Erreur/Timeout Ollama bloc {i}: {e}. Fallback vers l'extraction par règles.")
            chunk_reqs = _fallback_extract_requirements(chunk)
            for r in chunk_reqs:
                r["id"] = f"REQ-{req_counter:03d}"
                req_counter += 1
                all_requirements.append(r)

    if not all_requirements:
        print("[req_extractor] Utilisation de l'extracteur heuristique Regex de secours.")
        all_requirements = _fallback_extract_requirements(tech_pages)

    return all_requirements


def _fallback_extract_requirements(pages: list) -> list:
    requirements = []
    req_counter = 1

    # Patterns pour détecter des exigences (Article X, tirets, puces, exigences chiffrées)
    article_pattern = re.compile(r'(?:Article|Section|Chapitre|\bLot\b|\bExigence\b)\s*\d+[\s:-]+([^\n]+)', re.IGNORECASE)
    bullet_pattern = re.compile(r'^\s*[-•*\d+\.]\s*([A-Za-zÀ-ÿ].{15,})', re.MULTILINE)

    for p in pages:
        page_num = p.get("page_num", 1)
        text = p.get("text", "")
        lines = [line.strip() for line in text.splitlines() if len(line.strip()) > 10]

        for line in lines:
            m_art = article_pattern.search(line)
            m_bul = bullet_pattern.search(line)

            if m_art or m_bul or any(kw in line.lower() for kw in ["système", "appareil", "fourniture", "garantie", "capacité", "puissance", "conforme", "spécification", "maintenance"]):
                if not any(r["text"] == line for r in requirements):
                    requirements.append({
                        "id": f"REQ-{req_counter:03d}",
                        "text": line,
                        "original_clause": line,
                        "cps_page": page_num,
                        "section": "Spécifications techniques",
                        "has_numeric_value": bool(re.search(r'\d+', line)),
                        "keywords": [w.lower() for w in re.findall(r'\b[a-zA-Zà-ÿ]{4,}\b', line)[:5]]
                    })
                    req_counter += 1

    return requirements
