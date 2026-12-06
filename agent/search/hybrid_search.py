"""
search/hybrid_search.py
Combine BM25 + recherche sémantique, déduplique et retourne les meilleurs candidats.
"""
import numpy as np
from typing import List, Dict
from .keyword_search  import keyword_search, build_bm25
from .semantic_search import semantic_search


def hybrid_search(query: str, chunks: List[Dict], embeddings: np.ndarray,
                  top_k: int = 15, alpha: float = 0.5) -> List[Dict]:
    """
    Recherche hybride : alpha * semantic + (1-alpha) * bm25.
    Retourne top_k résultats fusionnés et dédupliqués.
    """
    bm25 = build_bm25(chunks)

    kw_results  = keyword_search(query,  bm25,      chunks, top_k=top_k*2)
    sem_results = semantic_search(query, chunks,    embeddings, top_k=top_k*2)

    # Fusion par chunk_id
    merged: Dict[int, dict] = {}

    max_bm25 = max((r["bm25_score"]     for r in kw_results),  default=1) or 1
    max_sem  = max((r["semantic_score"] for r in sem_results), default=1) or 1

    for r in kw_results:
        cid = r["chunk_id"]
        merged[cid] = dict(r)
        merged[cid]["bm25_norm"] = r["bm25_score"] / max_bm25

    for r in sem_results:
        cid = r["chunk_id"]
        if cid in merged:
            merged[cid]["semantic_score"] = r["semantic_score"]
            merged[cid]["sem_norm"]       = r["semantic_score"] / max_sem
        else:
            merged[cid] = dict(r)
            merged[cid]["bm25_norm"] = 0.0
            merged[cid]["sem_norm"]  = r["semantic_score"] / max_sem

    # Score hybride
    for item in merged.values():
        bm25_n = item.get("bm25_norm",  0.0)
        sem_n  = item.get("sem_norm",   0.0)
        item["hybrid_score"] = alpha * sem_n + (1 - alpha) * bm25_n

    ranked = sorted(merged.values(), key=lambda x: x["hybrid_score"], reverse=True)
    return ranked[:top_k]
