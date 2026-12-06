"""
knowledge/indexer.py
Indexe tous les documents techniques (brochures) du dossier brochures.
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config_mhs import BROCHURES_DIR

from ..ingestion.pdf_reader import read_pdf
from .chunker    import chunk_pages
from .embeddings import encode
from .store      import save_index, load_index


def index_brochures(force: bool = False) -> dict:
    """
    Indexe toutes les brochures du dossier BROCHURES_DIR.
    Si force=False, ne réindexe pas si l'index existe déjà.
    """
    chunks, embeddings = load_index()
    if chunks and not force:
        return {"status": "already_indexed", "chunks": len(chunks)}

    all_chunks = []
    pdfs = list(BROCHURES_DIR.glob("*.pdf"))
    print(f"[indexer] {len(pdfs)} brochure(s) trouvée(s) dans {BROCHURES_DIR}")

    for pdf_path in pdfs:
        try:
            print(f"  -> Lecture : {pdf_path.name}")
            pages  = read_pdf(pdf_path)
            chunks_doc = chunk_pages(pages, doc_name=pdf_path.name)
            all_chunks.extend(chunks_doc)
            print(f"    {len(chunks_doc)} chunks generes.")
        except Exception as e:
            print(f"  [ERROR] Erreur {pdf_path.name} : {e}")

    if not all_chunks:
        return {"status": "no_documents", "chunks": 0}

    print(f"[indexer] Génération des embeddings pour {len(all_chunks)} chunks...")
    texts = [c["text"] for c in all_chunks]
    embeddings = encode(texts)

    save_index(all_chunks, embeddings)
    return {"status": "indexed", "chunks": len(all_chunks), "documents": len(pdfs)}


def add_document(pdf_path) -> dict:
    """Ajoute un seul document à l'index existant."""
    import numpy as np
    pdf_path = Path(pdf_path)
    existing_chunks, existing_emb = load_index()

    pages  = read_pdf(pdf_path)
    new_chunks = chunk_pages(pages, doc_name=pdf_path.name)
    new_emb    = encode([c["text"] for c in new_chunks])

    all_chunks = existing_chunks + new_chunks
    all_emb    = np.vstack([existing_emb, new_emb]) if existing_emb is not None else new_emb

    save_index(all_chunks, all_emb)
    return {"status": "added", "new_chunks": len(new_chunks), "total": len(all_chunks)}
