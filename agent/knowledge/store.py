"""
knowledge/store.py
Stocke et charge l'index documentaire (chunks + embeddings) en JSON/numpy.
"""
import json
import numpy as np
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config_mhs import INDEX_DIR

INDEX_META  = INDEX_DIR / "chunks.json"
INDEX_EMB   = INDEX_DIR / "embeddings.npy"


def save_index(chunks: list, embeddings: np.ndarray):
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_META.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(str(INDEX_EMB), embeddings)
    print(f"[store] Index sauvegardé : {len(chunks)} chunks.")


def load_index():
    """Retourne (chunks, embeddings) ou ([], None) si absent."""
    if not INDEX_META.exists() or not INDEX_EMB.exists():
        return [], None
    chunks = json.loads(INDEX_META.read_text(encoding="utf-8"))
    embeddings = np.load(str(INDEX_EMB))
    return chunks, embeddings


def clear_index():
    for f in [INDEX_META, INDEX_EMB]:
        if f.exists():
            f.unlink()
    print("[store] Index effacé.")
