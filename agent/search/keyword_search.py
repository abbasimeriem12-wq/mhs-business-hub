"""
search/keyword_search.py
Recherche BM25 (full-text) dans les chunks indexés.
"""
from typing import List, Dict
from rank_bm25 import BM25Okapi
import re


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-zA-Zàâäéèêëîïôùûüç0-9]+", text.lower())


def build_bm25(chunks: List[Dict]) -> BM25Okapi:
    corpus = [_tokenize(c["text"]) for c in chunks]
    return BM25Okapi(corpus)


def keyword_search(query: str, bm25: BM25Okapi,
                   chunks: List[Dict], top_k: int = 10) -> List[Dict]:
    """Retourne les top_k chunks les plus pertinents par BM25."""
    tokens = _tokenize(query)
    scores = bm25.get_scores(tokens)
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[:top_k]

    results = []
    for idx, score in ranked:
        if score > 0:
            r = dict(chunks[idx])
            r["bm25_score"] = float(score)
            results.append(r)
    return results
