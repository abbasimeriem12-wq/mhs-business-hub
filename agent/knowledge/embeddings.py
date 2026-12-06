"""
knowledge/embeddings.py
Génère les embeddings via sentence-transformers.
"""
import numpy as np
from typing import List

_MODEL = None

def _get_model():
    global _MODEL
    if _MODEL is None:
        from sentence_transformers import SentenceTransformer
        _MODEL = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return _MODEL


def encode(texts: List[str]) -> np.ndarray:
    """Encode une liste de textes en vecteurs numpy."""
    model = _get_model()
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Similarité cosinus entre deux vecteurs normalisés."""
    return float(np.dot(a, b))
