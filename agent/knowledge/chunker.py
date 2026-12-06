"""
knowledge/chunker.py
Découpe les pages en chunks avec métadonnées.
"""
from typing import List, Dict


def chunk_pages(pages: List[Dict], doc_name: str,
                chunk_size: int = 500, overlap: int = 100) -> List[Dict]:
    """
    Découpe une liste de pages en chunks de texte avec métadonnées.
    Conserve le numéro de page source.
    """
    chunks = []
    chunk_id = 0

    for page in pages:
        text = page["text"]
        if not text or len(text) < 30:
            continue

        page_num = page["page_num"]

        # Si la page est courte, un seul chunk
        if len(text) <= chunk_size:
            chunks.append({
                "chunk_id":   chunk_id,
                "doc_name":   doc_name,
                "page_num":   page_num,
                "text":       text,
                "keywords":   _extract_keywords(text),
            })
            chunk_id += 1
            continue

        # Sinon, découper avec overlap
        words = text.split()
        start = 0
        while start < len(words):
            end   = min(start + chunk_size, len(words))
            chunk_text = " ".join(words[start:end])
            chunks.append({
                "chunk_id":   chunk_id,
                "doc_name":   doc_name,
                "page_num":   page_num,
                "text":       chunk_text,
                "keywords":   _extract_keywords(chunk_text),
            })
            chunk_id += 1
            start += chunk_size - overlap

    return chunks


def _extract_keywords(text: str) -> List[str]:
    """Extrait les mots significatifs (> 4 lettres)."""
    import re
    words = re.findall(r"\b[a-zA-Zàâäéèêëîïôùûüç]{4,}\b", text.lower())
    # Dédupliquer et garder les 20 plus fréquents
    from collections import Counter
    return [w for w, _ in Counter(words).most_common(20)]
