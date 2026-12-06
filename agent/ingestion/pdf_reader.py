"""
ingestion/pdf_reader.py
Lit un PDF page par page et retourne une liste de pages avec numéro et texte.
"""
from pathlib import Path
from typing import List, Dict
import pdfplumber


def read_pdf(path) -> List[Dict]:
    """
    Lit un PDF (ou fichier texte/docx en fallback) et retourne une liste de pages.
    Returns: [{"page_num": 1, "text": "...", "char_count": 123}, ...]
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")

    pages = []
    
    # Si le fichier est un fichier texte ou non-PDF
    if path.suffix.lower() in [".txt", ".log", ".csv", ".json", ".md"]:
        try:
            with open(str(path), "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            # Séparer par pages fictives ou blocs
            paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
            if not paragraphs:
                paragraphs = [content]
            for i, p in enumerate(paragraphs, start=1):
                pages.append({"page_num": i, "text": p, "char_count": len(p)})
            return pages
        except Exception:
            pass

    try:
        with pdfplumber.open(str(path)) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                text = " ".join(text.split())  # nettoyer espaces multiples
                pages.append({
                    "page_num": i,
                    "text": text,
                    "char_count": len(text),
                })
    except Exception as e:
        print(f"[pdf_reader] Fallback lecture texte pour {path.name}: {e}")
        try:
            with open(str(path), "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            pages.append({"page_num": 1, "text": content, "char_count": len(content)})
        except Exception as ex:
            print(f"[pdf_reader] Échec total lecture {path.name}: {ex}")

    return pages
