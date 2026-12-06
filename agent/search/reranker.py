"""
search/reranker.py
Rerankage des candidats via Gemini pour valider pertinence.
"""
import sys
from pathlib import Path
from typing import List, Dict
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from agent.llm import call_gemini


def rerank(requirement: Dict, candidates: List[Dict], top_k: int = 5) -> List[Dict]:
    """
    Rerankage léger : Gemini note chaque candidat de 0 à 10 selon pertinence.
    Retourne les top_k meilleurs.
    """
    if not candidates:
        return []

    req_text = requirement.get("text", "")
    candidate_summaries = []
    for i, c in enumerate(candidates[:10]):  # max 10 candidats
        candidate_summaries.append(
            f"[{i}] {c['doc_name']} p.{c['page_num']} : {c['text'][:200]}"
        )

    system_prompt = "Tu es un expert en conformité technique. Réponds uniquement en JSON."
    prompt = f"""Exigence : {req_text}

Candidats :
{chr(10).join(candidate_summaries)}

Pour chaque candidat, donne un score de 0 à 10 (10 = répond parfaitement à l'exigence).
Réponds UNIQUEMENT en JSON : {{"scores": [8, 3, 10, 0, ...]}}"""

    try:
        data   = call_gemini(system_prompt=system_prompt, user_content=prompt, json_mode=True)
        scores = data.get("scores", [])

        scored = []
        for i, c in enumerate(candidates[:10]):
            score = scores[i] if i < len(scores) else 0
            r = dict(c)
            r["rerank_score"] = score
            scored.append(r)

        scored.sort(key=lambda x: x["rerank_score"], reverse=True)
        return scored[:top_k]

    except Exception:
        # Fallback : retourner les candidats triés par hybrid_score
        return sorted(candidates, key=lambda x: x.get("hybrid_score", 0), reverse=True)[:top_k]
