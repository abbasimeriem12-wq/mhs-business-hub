"""
search/semantic_search.py
Recherche par similarité cosinus (embeddings).
"""
import numpy as np
from typing import List, Dict
from ..knowledge.embeddings import encode, cosine_similarity


def semantic_search(query: str, chunks: List[Dict],
                    embeddings: np.ndarray, top_k: int = 10) -> List[Dict]:
    """Retourne les top_k chunks les plus proches sémantiquement."""
    query_emb = encode([query])[0]
    scores = [cosine_similarity(query_emb, embeddings[i]) for i in range(len(embeddings))]
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]

    results = []
    for idx, score in ranked:
        r = dict(chunks[idx])
        r["semantic_score"] = float(score)
        results.append(r)
    return results
