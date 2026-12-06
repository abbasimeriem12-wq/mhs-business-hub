"""
agent/pipeline.py
Orchestre les 22 étapes du pipeline complet de réponse aux AO.
"""
import json
import sys
from pathlib import Path
from datetime import datetime
sys.path.insert(0, str(Path(__file__).parent.parent))
from database import get_db_connection
from .memory.corrections_memory import find_similar_correction

from .ingestion.pdf_reader        import read_pdf
from .ingestion.doc_classifier    import classify_document
from .cps.section_detector        import detect_sections
from .cps.req_extractor           import extract_requirements
from .cps.req_normalizer          import normalize_all
from .knowledge.indexer           import index_brochures
from .knowledge.store             import load_index
from .search.hybrid_search        import hybrid_search
from .search.reranker             import rerank
from .verification.evidence_validator import validate_all_candidates
from .verification.compliance_engine  import classify_compliance
from .response.response_generator     import generate_response
from .response.metadata_extractor     import extract_metadata
from .pdf.fiche_generator             import generate_pdf
from config_mhs                       import DOSSIERS_DIR


def _update_status(analysis_id: int, status: str, step: str):
    conn = get_db_connection()
    conn.execute(
        "UPDATE ao_analyses SET status=?, current_step=?, updated_at=? WHERE id=?",
        (status, step, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), analysis_id)
    )
    conn.commit()
    conn.close()


def _warmup_ollama():
    """Envoie un appel minimal à Ollama pour le préchauffer (charger le modèle en RAM GPU)."""
    from agent.llm import call_llm
    try:
        print("[pipeline] Préchauffage Ollama...")
        call_llm(system_prompt="Tu es un assistant.", user_content="Réponds: OK", json_mode=False, timeout=60)
        print("[pipeline] Ollama prêt.")
    except Exception as e:
        print(f"[pipeline] Préchauffage Ollama échoué (sera réessayé): {e}")


def run_pipeline(analysis_id: int, cps_path: str, tender_id, year=None) -> dict:
    """
    Pipeline complet : CPS → exigences → recherche → conformité → PDF.
    """
    cps_path = Path(cps_path)
    print(f"[ANALYSE] Fichier reçu : {cps_path.name}")

    # ── Préchauffage Ollama ───────────────────────────────────────
    _warmup_ollama()

    # ── Étape 1 : Lecture du CPS ──────────────────────────────────
    _update_status(analysis_id, "running", "Lecture du CPS")
    pages = read_pdf(cps_path)
    print(f"[pipeline] {len(pages)} pages lues.")

    # ── Étape 2 : Extraction métadonnées ──────────────────────────
    _update_status(analysis_id, "running", "Extraction métadonnées")
    metadata = extract_metadata(pages)

    # ── Étape 3 : Détection sections techniques ───────────────────
    _update_status(analysis_id, "running", "Détection sections")
    sections_info    = detect_sections(pages)
    technical_pages  = sections_info.get("technical_pages", [p["page_num"] for p in pages])

    # ── Étape 4 : Extraction exigences ────────────────────────────
    _update_status(analysis_id, "running", "Extraction exigences")
    requirements = extract_requirements(pages, technical_pages)
    requirements = normalize_all(requirements)
    print(f"[ANALYSE] Extraction terminée : {len(requirements)} exigences extraites")

    # ── Étape 5 : Indexation brochures ────────────────────────────
    _update_status(analysis_id, "running", "Indexation documents")
    index_brochures(force=False)
    chunks, embeddings = load_index()
    if not chunks:
        _update_status(analysis_id, "error", "Aucun document indexé")
        return {"error": "Aucune brochure disponible dans l'index. Importez des documents techniques."}

    # ── Étapes 6-11 : Recherche + validation par exigence ─────────
    _update_status(analysis_id, "running", "Analyse de conformité")
    results = []
    for req in requirements:
        print(f"\n[MEMORY] Recherche de correction validée...")
        corr = find_similar_correction(req["text"], threshold=0.90)
        if corr:
            sim_score = corr.get("_similarity", 0.0)
            src_type = corr.get("source_type", "expert_reference_pdf")
            print(f"[MEMORY] Match trouvé")
            print(f"[MEMORY] Similarité : {sim_score:.2f}")
            print(f"[MEMORY] Source : {src_type}")
            print(f"[MEMORY] Réponse validée utilisée")
            
            compliance = {
                "status": corr.get("status", "CONFORME"),
                "confidence": sim_score,
                "explanation": f"Réponse validée d'expert ({src_type})",
                "evidences": corr.get("sources", []),
            }
            result = {
                "id": req["id"],
                "requirement_text": req["text"],
                "cps_page": req.get("cps_page"),
                "cps_section": req.get("section", ""),
                "response_text": corr.get("answer", ""),
                "status": compliance["status"],
                "confidence": compliance["confidence"],
                "explanation": compliance["explanation"],
                "evidences": compliance["evidences"],
                "from_validated_correction": True,
                "correction_id": corr.get("id"),
            }
            results.append(result)
            doc_status = "DOCUMENTE" if compliance['status'] in ["CONFORME", "PARTIELLEMENT_CONFORME"] else "NON_DOCUMENTE"
            print(f"[ANALYSE] {req['id']} -> {doc_status} ({compliance['status']}) [MEMOIRE]")
            print(f"[DEBUG] [FINAL] {req['id']} -> {compliance['status']}\n")
            continue
        # Existing hybrid search flow
        print(f"\n[DEBUG] [REQUIREMENT] {req['text']}")
        candidates = hybrid_search(req["text"], chunks, embeddings, top_k=15)
        docs_trouves = list(set(c["doc_name"] for c in candidates))
        print(f"[DEBUG] [DOC_SEARCH] Nombre de documents trouvés : {len(docs_trouves)}")
        if docs_trouves:
            print(f"[DEBUG] [DOC_SEARCH] Documents analysés : {', '.join(docs_trouves)}")
            print(f"[DEBUG] [SEARCH] Recherche effectuée dans {len(candidates)} passages (chunks) extraits de ces documents.")
        else:
            print("[DEBUG] [DOC_SEARCH] Documents analysés : Aucun")
            print("[DEBUG] [SEARCH] Recherche effectuée : aucune correspondance trouvée dans l'index.")
        top_candidates = rerank(req, candidates, top_k=3)
        valid_evidences = validate_all_candidates(req, top_candidates)
        compliance = classify_compliance(req, valid_evidences)
        if valid_evidences:
            for ev in valid_evidences:
                print(f"[DEBUG] [SEARCH] Résultat trouvé : document {ev['doc_name']} (page {ev['page_num']})")
                print(f"[DEBUG] [SEARCH] Passage transmis à Gemini : {ev.get('chunk_text', '')[:150]}...")
        else:
            print("[DEBUG] [SEARCH] Aucun résultat trouvé (ou validé) pour cette exigence.")
        if compliance["status"] == "NON_DOCUMENTE":
            if not candidates:
                cause = "1. Aucun document trouvé (mots-clés/sémantique)."
            elif not valid_evidences:
                cause = "2. Documents trouvés mais aucune information pertinente validée."
            else:
                cause = "3. Information trouvée mais le modèle n'a pas pu l'utiliser (confiance trop faible)."
            print(f"[DEBUG] Raison précise 'Non documenté' : {cause}")
            compliance["explanation"] = f"Non documenté ({cause})"
        response_text = generate_response(req, compliance)
        result = {
            "id": req["id"],
            "requirement_text": req["text"],
            "cps_page": req.get("cps_page"),
            "cps_section": req.get("section", ""),
            "response_text": response_text,
            "status": compliance["status"],
            "confidence": compliance.get("confidence", 0.0),
            "explanation": compliance.get("explanation", ""),
            "evidences": compliance.get("evidences", []),
        }
        results.append(result)
        doc_status = "DOCUMENTE" if compliance['status'] in ["CONFORME", "PARTIELLEMENT_CONFORME"] else "NON_DOCUMENTE"
        print(f"[ANALYSE] {req['id']} -> {doc_status} ({compliance['status']})")
        print(f"[DEBUG] [FINAL] {req['id']} -> {compliance['status']}\n")

    print(f"[ANALYSE] Recherche terminée")
    print(f"[ANALYSE] Résultats générés : {len(results)}")

    # ── Étape 12 : Sauvegarde en base ─────────────────────────────
    _update_status(analysis_id, "running", "Sauvegarde résultats")
    conn = get_db_connection()
    for r in results:
        evidences_json = json.dumps(r["evidences"], ensure_ascii=False)
        conn.execute("""
            INSERT OR REPLACE INTO ao_requirements
                (analysis_id, req_id, requirement_text, cps_page, cps_section,
                 response_text, status, confidence, explanation, evidences_json)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (
            analysis_id, r["id"], r["requirement_text"], r["cps_page"], r["cps_section"],
            r["response_text"], r["status"], r["confidence"], r["explanation"], evidences_json
        ))
        
        # Enregistrer aussi dans cps_clauses pour la compatibilité frontend complète
        ev_doc = r["evidences"][0]["document"] if r["evidences"] else "—"
        ev_page = r["evidences"][0]["page"] if r["evidences"] else None
        c_status = "Conforme" if r["status"] == "CONFORME" else ("Non-conforme" if r["status"] == "NON_CONFORME" else ("Partiellement Conforme" if r["status"] == "PARTIELLEMENT_CONFORME" else "Non documenté"))
        conn.execute("""
            INSERT INTO cps_clauses
                (analysis_id, article_number, clause_title, requirement_text, matched_product_name,
                 compliance_status, ai_explanation, brochure_file, brochure_page)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            analysis_id, r["id"], r["cps_section"] or "Spécification technique", r["requirement_text"],
            ev_doc, c_status, r["response_text"], ev_doc, ev_page
        ))

    metadata_json = json.dumps(metadata, ensure_ascii=False)
    conn.execute("UPDATE ao_analyses SET metadata_json=? WHERE id=?",
                 (metadata_json, analysis_id))
    
    # Mettre à jour aussi cps_analyses si elle contient cette analyse
    conn.execute("UPDATE cps_analyses SET status='Analysé', equipment_detected=? WHERE tender_id=?",
                 (metadata.get("equipment", "Matériel Médical"), str(tender_id)))
    conn.commit()
    conn.close()

    # ── Étape 13 : Génération PDF ─────────────────────────────────
    _update_status(analysis_id, "running", "Génération PDF")
    if year:
        pdf_dir = DOSSIERS_DIR / str(tender_id) / str(year)
    else:
        pdf_dir = DOSSIERS_DIR / str(tender_id)
    pdf_dir.mkdir(parents=True, exist_ok=True)
    clean_tid = str(tender_id).replace('/', '_')
    pdf_path = pdf_dir / f"fiche_ao_{clean_tid}.pdf"

    analysis_data = {
        "metadata":     metadata,
        "requirements": results,
    }
    generate_pdf(analysis_data, str(pdf_path))

    # ── Finalisation ──────────────────────────────────────────────
    _update_status(analysis_id, "done", "Terminé")
    conn = get_db_connection()
    conn.execute("UPDATE ao_analyses SET pdf_path=? WHERE id=?",
                 (str(pdf_path), analysis_id))
    conn.commit()
    conn.close()

    # Statistiques
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    return {
        "analysis_id": analysis_id,
        "metadata":    metadata,
        "requirements_count": len(results),
        "conformes":          counts.get("CONFORME", 0),
        "partiellement":      counts.get("PARTIELLEMENT_CONFORME", 0),
        "non_conformes":      counts.get("NON_CONFORME", 0),
        "non_documentes":     counts.get("NON_DOCUMENTE", 0),
        "pdf_path":           str(pdf_path),
        "requirements":       results,
    }
