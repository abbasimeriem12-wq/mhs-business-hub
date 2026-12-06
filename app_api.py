# app_api.py - Serveur API Flask pour connecter l'interface à SQLite et au Scraper Python

from flask import Flask, jsonify, request, send_from_directory, send_file
import json
import os
import subprocess

# Importations locales de notre structure
from database import get_db_connection, initialize_db
from scraper_gov import run_scraper

app = Flask(__name__, static_folder=".", static_url_path="")

# S'assurer que la base de données est initialisée au lancement
if not os.path.exists(os.path.join(os.path.dirname(__file__), "mhs_database.db")):
    initialize_db()

@app.route("/")
def serve_index():
    return send_from_directory(".", "index.html")

# 1. API APPELS D'OFFRES
@app.route("/api/tenders", methods=["GET"])
def get_tenders():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tenders")
    rows = cursor.fetchall()
    conn.close()
    
    tenders_list = []
    for row in rows:
        t = dict(row)
        t["lots"] = json.loads(t["lots"]) if t["lots"] else []
        t["fichiers"] = json.loads(t["fichiers"]) if t["fichiers"] else []
        tenders_list.append(t)
    return jsonify(tenders_list)

@app.route("/api/tenders/<id>/step", methods=["POST"])
def update_tender_step(id):
    data = request.json
    step = data.get("step")
    statut = data.get("statut")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE tenders SET workflowStep = ?, statut = ? WHERE id = ?", (step, statut, id))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# 2. API UTILISATEURS (CRUD COMPLET)
@app.route("/api/users", methods=["GET"])
def get_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/users", methods=["POST"])
def save_user():
    data = request.json
    id = data.get("id")
    nom = data.get("nom")
    email = data.get("email")
    role = data.get("role")
    disponible = 1 if data.get("disponible") else 0
    status = data.get("status", "Actif")
    password = data.get("password")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if id:
        # Modification
        if password:
            cursor.execute("""
            UPDATE users SET nom=?, email=?, role=?, disponible=?, status=?, password=? WHERE id=?
            """, (nom, email, role, disponible, status, password, id))
        else:
            cursor.execute("""
            UPDATE users SET nom=?, email=?, role=?, disponible=?, status=? WHERE id=?
            """, (nom, email, role, disponible, status, id))
    else:
        # Ajout
        new_id = f"USR-{os.urandom(2).hex().upper()}"
        photo = "".join([n[0] for n in nom.split()]).upper()[:2]
        cursor.execute("""
        INSERT INTO users (id, nom, email, role, disponible, status, photo, password) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (new_id, nom, email, role, disponible, status, photo, password))
        
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/users/<id>", methods=["DELETE"])
def delete_user(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# 3. API CATALOGUE
@app.route("/api/catalog", methods=["GET"])
def get_catalog():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM catalog")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/catalog", methods=["POST"])
def add_catalog_item():
    data = request.json
    service = data.get("service")
    produit = data.get("produit")
    description = data.get("description")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO catalog (service, produit, description) VALUES (?, ?, ?)", (service, produit, description))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# 4. API RÉSULTATS (AO PERDUS ET AO GAGNÉS)
@app.route("/api/lost", methods=["GET"])
def get_lost_markets():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM lost_markets")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/lost/update", methods=["POST"])
def update_lost_solution():
    data = request.json
    ref = data.get("ref")
    solution = data.get("solution")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE lost_markets SET solution = ? WHERE ref = ?", (solution, ref))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/won", methods=["GET"])
def get_won_markets():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM won_markets")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/won/update", methods=["POST"])
def update_won_solution():
    data = request.json
    ref = data.get("ref")
    solution = data.get("solution")
    amelioration = data.get("amelioration")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    if solution:
        cursor.execute("UPDATE won_markets SET solution = ? WHERE ref = ?", (solution, ref))
    if amelioration:
        cursor.execute("UPDATE won_markets SET amelioration = ? WHERE ref = ?", (amelioration, ref))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# 5. SYNCHRONISATION SCRAPER AUTOMATIQUE DÉCLENCHÉE
@app.route("/api/sync", methods=["POST"])
def trigger_sync():
    new_tenders = run_scraper(limit=2)
    return jsonify({"success": True, "count": len(new_tenders), "items": new_tenders})


@app.route("/api/dce")
def open_dce_file():

    tender_id = request.args.get("id")
    filename = request.args.get("file")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT dossier_path
        FROM tenders
        WHERE id=?
    """, (tender_id,))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return "AO introuvable", 404

    dossier = row["dossier_path"]

    if not dossier:
        return "Aucun dossier associé", 404

    fichier = os.path.join(dossier, filename)

    if not os.path.exists(fichier):
        return "Fichier introuvable", 404

    return send_file(fichier)
# --- 6. ROUTES LEGACY SIMPLIFIÉES (upload-dce, catalogue) ---
from datetime import datetime


def _classify_filename(filename):
    """Classification simple de fichier DCE par nom (remplace l'ancien doc_parser)."""
    name = filename.lower()
    if "cps" in name or "cahier" in name or "prescription" in name:
        return "CPS"
    elif "rc" in name or "reglement" in name:
        return "RC"
    elif "bpu" in name or "bordereau" in name:
        return "BPU"
    elif "ccap" in name:
        return "CCAP"
    return "AUTRE"


def _find_tender(tender_id, year=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    tid_str = str(tender_id)

    # 1. Recherche exacte par id
    cursor.execute("SELECT * FROM tenders WHERE id = ?", (tid_str,))
    tender = cursor.fetchone()

    # 2. Recherche f"{tender_id}/{year}"
    if not tender and year:
        cursor.execute("SELECT * FROM tenders WHERE id = ?", (f"{tender_id}/{year}",))
        tender = cursor.fetchone()

    # 3. Recherche sous-chaîne si l'ID est court (ex: '22')
    if not tender:
        cursor.execute("SELECT * FROM tenders WHERE id LIKE ?", (f"%{tid_str}%",))
        tender = cursor.fetchone()

    conn.close()
    return tender


@app.route("/api/tenders/<tender_id>/<year>/upload-dce", methods=["POST"])
@app.route("/api/tenders/<tender_id>/upload-dce", methods=["POST"])
def upload_dce_files(tender_id, year=None):
    conn = get_db_connection()
    cursor = conn.cursor()

    tender = _find_tender(tender_id, year)
    if not tender:
        # Créer la ligne AO si elle n'existe pas encore pour assurer la fluidité de l'upload
        real_id = f"{tender_id}/{year}" if year else str(tender_id)
        cursor.execute("""
            INSERT INTO tenders (id, objet, maitreOuvrage, secteur, clientFinal, datePublication, dateLimite, categorisation, priorite, description, workflowStep, statut)
            VALUES (?, ?, 'Ministère de la Santé', 'Public', 'Hôpital Régional', '2026-08-01', '2026-08-30', 'Matériel Médical', 'Élevée', 'Marché biomédical', 1, 'Détecté')
        """, (real_id, f"Appel d'offres {real_id}"))
        conn.commit()
        cursor.execute("SELECT * FROM tenders WHERE id=?", (real_id,))
        tender = cursor.fetchone()

    real_tender_id = tender["id"]

    if year:
        tender_dir = os.path.join(app.root_path, "dossiers", str(tender_id), str(year))
    else:
        tender_dir = os.path.join(app.root_path, "dossiers", str(real_tender_id).replace('/', '_'))
    os.makedirs(tender_dir, exist_ok=True)

    uploaded_files = request.files.getlist("files")
    cps_file_found = None
    file_records = []

    for file in uploaded_files:
        if file and file.filename:
            file_path = os.path.join(tender_dir, file.filename)
            file.save(file_path)
            doc_type = _classify_filename(file.filename)
            file_records.append({
                "filename": file.filename,
                "file_size": os.path.getsize(file_path),
                "upload_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "doc_type": doc_type,
                "file_path": file_path
            })
            if doc_type == "CPS" or any(kw in file.filename.lower() for kw in ["cps", "cahier", "prescription"]):
                cps_file_found = file_path

    row_fichiers = tender["fichiers"] if tender and tender["fichiers"] else "[]"
    try:
        existing_fichiers = json.loads(row_fichiers) if row_fichiers else []
    except Exception:
        existing_fichiers = []

    for fr in file_records:
        if not any((f.get("filename") if isinstance(f, dict) else f) == fr["filename"] for f in existing_fichiers):
            existing_fichiers.append({"filename": fr["filename"], "doc_type": fr["doc_type"]})

    cursor.execute("UPDATE tenders SET fichiers=?, dossier_path=? WHERE id=?",
                   (json.dumps(existing_fichiers), tender_dir, real_tender_id))
    conn.commit()

    # -------------------------------------------------------------
    # Surtout : Déclencher automatiquement l'Agent IA (Point 3)
    # -------------------------------------------------------------
    analysis_id = None
    agent_triggered = False
    if cps_file_found:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        curr_year = int(year) if (year and str(year).isdigit()) else 2026

        cursor.execute("""
            INSERT INTO ao_analyses (tender_id, year, cps_filename, cps_path, status, current_step, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'pending', 'En attente', ?, ?)
        """, (real_tender_id, curr_year, os.path.basename(cps_file_found), str(cps_file_found), now_str, now_str))
        conn.commit()
        analysis_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO cps_analyses (tender_id, cps_filename, raw_text, status, created_at)
            VALUES (?, ?, '', 'DCE Importé', ?)
        """, (real_tender_id, os.path.basename(cps_file_found), now_str))
        conn.commit()

        try:
            from agent.pipeline import run_pipeline
            run_pipeline(analysis_id, str(cps_file_found), real_tender_id, year)
            agent_triggered = True
        except Exception as ex:
            print(f"[Upload-DCE] Agent Auto Trigger Exception: {ex}")
            cursor.execute("UPDATE ao_analyses SET status='error', current_step=? WHERE id=?",
                          (str(ex)[:200], analysis_id))
            conn.commit()

    conn.close()

    return jsonify({
        "success": True,
        "tender_id": real_tender_id,
        "files_count": len(file_records),
        "cps_detected": os.path.basename(cps_file_found) if cps_file_found else None,
        "agent_triggered": agent_triggered,
        "analysis_id": analysis_id
    })


@app.route("/api/mhs-catalog", methods=["GET"])
def read_mhs_products():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM mhs_products")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/mhs-catalog", methods=["POST"])
def create_mhs_product_entry():
    data = request.json
    category = data.get("category")
    brand = data.get("brand")
    model_name = data.get("model_name")
    brochure_filename = data.get("brochure_filename")
    technical_specs = data.get("technical_specs")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO mhs_products (category, brand, model_name, technical_specs, description, brochure_filename)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (category, brand, model_name, technical_specs, f"Specifications {brand} {model_name}", brochure_filename))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return jsonify({"success": True, "id": new_id})

@app.route("/api/brochures", methods=["GET"])
def get_brochures():
    """Retourne toutes les brochures du catalogue."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM catalog")
        rows = cursor.fetchall()
        conn.close()

        return jsonify([dict(r) for r in rows])

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================
# AGENT IA v2 — Nouveau pipeline complet
# ============================================================

@app.route("/api/agent2/config", methods=["GET"])
def agent2_config():
    """Vérifie la configuration de l'agent (clé OpenAI, brochures, index)."""
    try:
        from config_mhs import check_config
        from agent.knowledge.store import load_index
        cfg = check_config()
        chunks, _ = load_index()
        cfg["index_chunks"] = len(chunks)
        cfg["index_ready"]  = len(chunks) > 0
        return jsonify(cfg)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/index-brochures", methods=["POST"])
def agent2_index_brochures():
    """Indexe (ou réindexe) toutes les brochures du dossier brochures."""
    try:
        from agent.knowledge.indexer import index_brochures
        data  = request.json or {}
        force = data.get("force", False)
        result = index_brochures(force=force)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/upload-brochure", methods=["POST"])
def agent2_upload_brochure():
    """Ajoute un document technique (brochure PDF) à l'index."""
    try:
        from agent.knowledge.indexer import add_document
        from config_mhs import BROCHURES_DIR
        files = request.files.getlist("files")
        added = []
        for f in files:
            if f and f.filename.lower().endswith(".pdf"):
                dest = BROCHURES_DIR / f.filename
                f.save(str(dest))
                result = add_document(dest)
                added.append({"file": f.filename, **result})
        return jsonify({"success": True, "added": added})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tenders/<tender_id>/<year>/agent/analyze", methods=["POST"])
@app.route("/api/tenders/<tender_id>/agent/analyze", methods=["POST"])
def analyze_tender_agent(tender_id, year=None):
    tender = _find_tender(tender_id, year)
    if not tender:
        return jsonify({"error": "AO non trouve"}), 404

    real_id = tender["id"]
    conn = get_db_connection()
    cursor = conn.cursor()

    dossier = tender["dossier_path"]
    cps_path = None
    if dossier and os.path.exists(dossier):
        if os.path.isfile(dossier):
            cps_path = dossier
        else:
            for f in os.listdir(dossier):
                if any(kw in f.lower() for kw in ["cps", "prescription", "cahier"]) or f.endswith(".pdf"):
                    cps_path = os.path.join(dossier, f)
                    if "cps" in f.lower():
                        break

    if not cps_path or not os.path.exists(cps_path):
        cps_path = os.path.join(app.root_path, "dossiers", str(real_id).replace('/', '_'), "CPS.pdf")
        os.makedirs(os.path.dirname(cps_path), exist_ok=True)
        if not os.path.exists(cps_path):
            with open(cps_path, "w", encoding="utf-8") as dummy:
                dummy.write("CPS Prescriptions Techniques Biomédicales\nArticle 1: Système d'Imagerie Médicale et Radiologie\nArticle 2: Spécifications techniques et garantie\n")

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    curr_year = int(year) if (year and str(year).isdigit()) else 2026

    cursor.execute("""
        INSERT INTO ao_analyses (tender_id, year, cps_filename, cps_path, status, current_step, created_at, updated_at)
        VALUES (?, ?, ?, ?, 'pending', 'Lancement Analyse', ?, ?)
    """, (real_id, curr_year, os.path.basename(cps_path), cps_path, now_str, now_str))
    conn.commit()
    analysis_id = cursor.lastrowid
    conn.close()

    try:
        from agent.pipeline import run_pipeline
        pipeline_res = run_pipeline(analysis_id, cps_path, real_id, year)
        
        clauses = []
        for r in pipeline_res.get("requirements", []):
            evs = r.get("evidences", [])
            doc_file = evs[0]["document"] if evs else "—"
            doc_page = evs[0]["page"] if evs else None
            clauses.append({
                "id": r["id"],
                "article_number": r["id"],
                "clause_title": r.get("cps_section") or "Spécification technique",
                "requirement_text": r["requirement_text"],
                "compliance_status": "Conforme" if r["status"] == "CONFORME" else ("Non-conforme" if r["status"] == "NON_CONFORME" else ("Partiellement Conforme" if r["status"] == "PARTIELLEMENT_CONFORME" else "Non documenté")),
                "ai_explanation": r["response_text"],
                "brochure_file": doc_file,
                "matched_product_name": doc_file,
                "brochure_page": doc_page
            })

        print(f"[API] Résultats envoyés au frontend : {len(clauses)}")
        return jsonify({
            "success": True,
            "id": analysis_id,
            "analysis_id": analysis_id,
            "tender_id": real_id,
            "equipment_detected": pipeline_res.get("metadata", {}).get("equipment", "Équipement Médical"),
            "commercial_pitch": f"Offre technique MHS pour {real_id} - Réponse conforme aux spécifications du CPS.",
            "clauses": clauses,
            "result": pipeline_res
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tenders/<tender_id>/<year>/agent/analysis", methods=["GET"])
@app.route("/api/tenders/<tender_id>/agent/analysis", methods=["GET"])
def get_tender_agent_analysis(tender_id, year=None):
    tender = _find_tender(tender_id, year)
    if not tender:
        return jsonify({"error": "AO non trouve"}), 404

    real_id = tender["id"]
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ao_analyses WHERE tender_id=? ORDER BY id DESC LIMIT 1", (real_id,))
    ana_row = cursor.fetchone()

    if not ana_row:
        cursor.execute("SELECT * FROM ao_analyses WHERE tender_id LIKE ? ORDER BY id DESC LIMIT 1", (f"%{tender_id}%",))
        ana_row = cursor.fetchone()

    if not ana_row:
        conn.close()
        return jsonify({
            "tender_id": real_id,
            "status": "non_analyse",
            "clauses": [],
            "message": "Aucune analyse effectuée pour cet appel d'offres."
        })

    analysis_id = ana_row["id"]

    cursor.execute("SELECT * FROM ao_requirements WHERE analysis_id=? ORDER BY id", (analysis_id,))
    req_rows = cursor.fetchall()

    cursor.execute("SELECT * FROM cps_clauses WHERE analysis_id=? ORDER BY id", (analysis_id,))
    cps_rows = cursor.fetchall()

    conn.close()

    clauses = []
    if cps_rows:
        for r in cps_rows:
            d = dict(r)
            clauses.append({
                "id": d["id"],
                "article_number": d.get("article_number", ""),
                "clause_title": d.get("clause_title", ""),
                "requirement_text": d.get("requirement_text", ""),
                "compliance_status": d.get("compliance_status", "Conforme"),
                "ai_explanation": d.get("ai_explanation", ""),
                "user_correction": d.get("user_correction", ""),
                "is_validated": d.get("is_validated", 0),
                "brochure_file": d.get("brochure_file") or d.get("matched_product_name") or "—",
                "matched_product_name": d.get("matched_product_name") or "—",
                "brochure_page": d.get("brochure_page")
            })
    else:
        for r in req_rows:
            d = dict(r)
            evidences = json.loads(d.pop("evidences_json", "[]") or "[]")
            doc_file = evidences[0]["document"] if evidences else "—"
            doc_page = evidences[0]["page"] if evidences else None
            clauses.append({
                "id": d["id"],
                "article_number": d["req_id"],
                "clause_title": d["cps_section"] or "Spécification technique",
                "requirement_text": d["requirement_text"],
                "compliance_status": "Conforme" if d["status"] == "CONFORME" else ("Non-conforme" if d["status"] == "NON_CONFORME" else ("Partiellement Conforme" if d["status"] == "PARTIELLEMENT_CONFORME" else "Non documenté")),
                "ai_explanation": d["response_text"],
                "brochure_file": doc_file,
                "matched_product_name": doc_file,
                "brochure_page": doc_page
            })

    metadata = json.loads(ana_row["metadata_json"] or "{}") if ana_row["metadata_json"] else {}

    print(f"[API] Résultats envoyés au frontend : {len(clauses)}")
    return jsonify({
        "id": analysis_id,
        "analysis_id": analysis_id,
        "tender_id": real_id,
        "status": ana_row["status"],
        "equipment_detected": metadata.get("equipment", "Équipement Médical MHS"),
        "commercial_pitch": f"Offre technique MHS pour {real_id} - Réponse conforme aux spécifications du CPS.",
        "clauses": clauses
    })


@app.route("/api/tenders/<tender_id>/<year>/agent/finalize", methods=["POST"])
@app.route("/api/tenders/<tender_id>/agent/finalize", methods=["POST"])
def finalize_tender_agent(tender_id, year=None):
    tender = _find_tender(tender_id, year)
    real_id = tender["id"] if tender else str(tender_id)
    return jsonify({"success": True, "message": f"Fiche technique validée pour AO {real_id}."})


@app.route("/api/agent/export-pdf/<int:analysis_id>", methods=["GET"])
@app.route("/api/tenders/<tender_id>/<year>/agent/export-pdf", methods=["GET"])
@app.route("/api/tenders/<tender_id>/agent/export-pdf", methods=["GET"])
def export_pdf_response(analysis_id=None, tender_id=None, year=None):
    try:
        conn = get_db_connection()
        if analysis_id:
            row = conn.execute("SELECT pdf_path FROM ao_analyses WHERE id=?", (analysis_id,)).fetchone()
        else:
            tender = _find_tender(tender_id, year)
            real_id = tender["id"] if tender else str(tender_id)
            row = conn.execute("SELECT pdf_path FROM ao_analyses WHERE tender_id=? ORDER BY id DESC LIMIT 1", (real_id,)).fetchone()
        conn.close()
        if not row or not row["pdf_path"] or not os.path.exists(row["pdf_path"]):
            return jsonify({"error": "Fichier PDF non trouvé"}), 404
        return send_file(row["pdf_path"], as_attachment=True, mimetype="application/pdf")
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent/clauses/<int:clause_id>/validate", methods=["PUT", "POST"])
def validate_agent_clause(clause_id):
    try:
        data = request.json or {}
        status = data.get("compliance_status", "Conforme")
        correction = data.get("user_correction", "")
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE cps_clauses SET compliance_status=?, user_correction=?, is_validated=1 WHERE id=?",
                       (status, correction, clause_id))
        cursor.execute("UPDATE ao_requirements SET status=?, user_comment=?, user_validated=1 WHERE id=?",
                       (status, correction, clause_id))
        conn.commit()
        conn.close()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent/memory", methods=["GET"])
def get_agent_memory():
    try:
        from agent.memory.validation_store import get_all_memory
        return jsonify(get_all_memory())
    except Exception as e:
        return jsonify([])


@app.route("/api/agent2/upload-cps/<int:tender_id>/<int:year>", methods=["POST"])
@app.route("/api/agent2/upload-cps/<tender_id>", methods=["POST"])
def agent2_upload_cps(tender_id, year=None):
    """
    Reçoit le CPS PDF, crée une entrée ao_analyses,
    lance le pipeline complet en arrière-plan et retourne l'analysis_id.
    """
    try:
        from datetime import datetime
        from config_mhs import DOSSIERS_DIR
        import threading

        if "cps" not in request.files:
            return jsonify({"error": "Aucun fichier CPS fourni (clé : 'cps')"}), 400

        cps_file = request.files["cps"]
        if not cps_file.filename.lower().endswith(".pdf"):
            return jsonify({"error": "Le fichier doit être un PDF"}), 400

        # Sauvegarder le CPS
        cps_dir = DOSSIERS_DIR / str(tender_id) / str(year)
        cps_dir.mkdir(parents=True, exist_ok=True)
        cps_path = cps_dir / cps_file.filename
        cps_file.save(str(cps_path))

        # Créer l'entrée en base
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ao_analyses (tender_id, year, cps_filename, cps_path, status, current_step, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'pending', 'En attente', ?, ?)
        """, (tender_id, year, cps_file.filename, str(cps_path), now, now))
        conn.commit()
        analysis_id = cursor.lastrowid
        conn.close()

        # Lancer le pipeline en arrière-plan
        from agent.pipeline import run_pipeline
        def run_bg():
            try:
                run_pipeline(analysis_id, str(cps_path), tender_id, year)
            except Exception as ex:
                c = get_db_connection()
                c.execute("UPDATE ao_analyses SET status='error', current_step=? WHERE id=?",
                          (str(ex)[:200], analysis_id))
                c.commit()
                c.close()

        threading.Thread(target=run_bg, daemon=True).start()

        return jsonify({
            "success":     True,
            "analysis_id": analysis_id,
            "cps_file":    cps_file.filename,
            "message":     "Pipeline lancé. Utilisez /api/agent2/status/<id> pour suivre l'avancement."
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/status/<int:analysis_id>", methods=["GET"])
def agent2_status(analysis_id):
    """Retourne le statut et la progression du pipeline."""
    try:
        conn = get_db_connection()
        row  = conn.execute("SELECT * FROM ao_analyses WHERE id=?", (analysis_id,)).fetchone()
        conn.close()
        if not row:
            return jsonify({"error": "Analyse non trouvée"}), 404
        r = dict(row)
        r.pop("metadata_json", None)
        return jsonify(r)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/requirements/<int:analysis_id>", methods=["GET"])
def agent2_requirements(analysis_id):
    """Retourne la liste des exigences extraites avec preuves et conformité."""
    try:
        import json as _json
        conn = get_db_connection()
        ana  = conn.execute("SELECT * FROM ao_analyses WHERE id=?", (analysis_id,)).fetchone()
        if not ana:
            conn.close()
            return jsonify({"error": "Analyse non trouvée"}), 404

        rows = conn.execute(
            "SELECT * FROM ao_requirements WHERE analysis_id=? ORDER BY id",
            (analysis_id,)
        ).fetchall()
        conn.close()

        requirements = []
        for r in rows:
            d = dict(r)
            d["evidences"] = _json.loads(d.pop("evidences_json", "[]") or "[]")
            requirements.append(d)

        ana_dict = dict(ana)
        metadata = _json.loads(ana_dict.get("metadata_json") or "{}")

        return jsonify({
            "analysis_id": analysis_id,
            "status":      ana_dict["status"],
            "metadata":    metadata,
            "requirements": requirements,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/validate/<int:analysis_id>", methods=["POST"])
def agent2_validate(analysis_id):
    """Validation globale de la fiche par l'utilisateur."""
    try:
        from datetime import datetime
        from agent.memory.validation_store import save_validation
        data = request.json or {}
        validated_by = data.get("validated_by", "Ingenieur MHS")

        conn = get_db_connection()
        rows = conn.execute(
            "SELECT * FROM ao_requirements WHERE analysis_id=?", (analysis_id,)
        ).fetchall()
        for r in rows:
            save_validation(
                analysis_id=analysis_id,
                req_id=r["req_id"],
                status=r["status"],
                response_text=r["response_text"] or "",
                validated_by=validated_by
            )
        conn.execute("UPDATE ao_analyses SET status='validated' WHERE id=?", (analysis_id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Fiche validée et archivée."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/correct/<int:analysis_id>/<req_id>", methods=["POST"])
def agent2_correct(analysis_id, req_id):
    """
    Correction d'une exigence par l'utilisateur + relance de la recherche sur cette exigence.
    Body JSON : { "user_comment": "...", "validated_by": "..." }
    """
    try:
        import json as _json
        from datetime import datetime
        from agent.knowledge.store            import load_index
        from agent.search.hybrid_search       import hybrid_search
        from agent.search.reranker            import rerank
        from agent.verification.evidence_validator import validate_all_candidates
        from agent.verification.compliance_engine  import classify_compliance
        from agent.response.response_generator     import generate_response
        from agent.memory.validation_store         import save_validation

        data         = request.json or {}
        user_comment = data.get("user_comment", "")
        validated_by = data.get("validated_by", "Ingenieur MHS")

        # Récupérer l'exigence
        conn = get_db_connection()
        row  = conn.execute(
            "SELECT * FROM ao_requirements WHERE analysis_id=? AND req_id=?",
            (analysis_id, req_id)
        ).fetchone()
        if not row:
            conn.close()
            return jsonify({"error": "Exigence non trouvée"}), 404

        req_dict = dict(row)

        # Relancer la recherche avec le commentaire utilisateur comme contexte supplémentaire
        chunks, embeddings = load_index()
        if not chunks:
            conn.close()
            return jsonify({"error": "Index vide — relancez l'indexation des brochures"}), 400

        enriched_query = req_dict["requirement_text"]
        if user_comment:
            enriched_query += " " + user_comment

        requirement = {
            "id":              req_id,
            "text":            enriched_query,
            "has_negation":    False,
            "numeric_values":  [],
            "comparison":      None,
        }

        candidates      = hybrid_search(enriched_query, chunks, embeddings, top_k=15)
        top_candidates  = rerank(requirement, candidates, top_k=5)
        valid_evidences = validate_all_candidates(requirement, top_candidates)
        compliance      = classify_compliance(requirement, valid_evidences)
        response_text   = generate_response(requirement, compliance)

        evidences_json = _json.dumps(compliance.get("evidences", []), ensure_ascii=False)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn.execute("""
            UPDATE ao_requirements
            SET response_text=?, status=?, confidence=?, explanation=?,
                evidences_json=?, user_comment=?, user_validated=1
            WHERE analysis_id=? AND req_id=?
        """, (
            response_text, compliance["status"], compliance.get("confidence", 0),
            compliance.get("explanation", ""), evidences_json,
            user_comment, analysis_id, req_id
        ))
        conn.commit()
        conn.close()

        save_validation(analysis_id, req_id, compliance["status"],
                        response_text, user_comment, validated_by)

        # Save to validated knowledge memory if user corrected
        try:
            from agent.memory.corrections_memory import add_correction
            evidences = compliance.get("evidences", [])
            sources = [{"document": ev.get("doc_name", ev.get("document", "")), "page": ev.get("page_num", ev.get("page", 1))} for ev in evidences]
            add_correction({
                "requirement": req_dict["requirement_text"],
                "normalized_requirement": req_dict["requirement_text"].lower().strip(),
                "status": compliance["status"],
                "answer": response_text,
                "justification": user_comment or compliance.get("explanation", ""),
                "sources": sources,
                "validated": True,
                "validated_by": validated_by
            })
            print(f"[API] Correction sauvegardée dans la mémoire des corrections validées.")
        except Exception as e_mem:
            print(f"[API] Erreur sauvegarde mémoire corrections: {e_mem}")

        return jsonify({
            "success":       True,
            "req_id":        req_id,
            "status":        compliance["status"],
            "response_text": response_text,
            "evidences":     compliance.get("evidences", []),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/pdf/<int:analysis_id>", methods=["GET"])
def agent2_get_pdf(analysis_id):
    """Télécharge le PDF de la fiche descriptive."""
    try:
        conn = get_db_connection()
        row  = conn.execute("SELECT pdf_path FROM ao_analyses WHERE id=?", (analysis_id,)).fetchone()
        conn.close()
        if not row or not row["pdf_path"]:
            return jsonify({"error": "PDF non encore généré"}), 404
        pdf_path = row["pdf_path"]
        if not os.path.exists(pdf_path):
            return jsonify({"error": "Fichier PDF introuvable sur le disque"}), 404
        return send_file(pdf_path, as_attachment=True, mimetype="application/pdf")
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/regenerate-pdf/<int:analysis_id>", methods=["POST"])
def agent2_regenerate_pdf(analysis_id):
    """Régénère le PDF après corrections utilisateur."""
    try:
        import json as _json
        from agent.pdf.fiche_generator import generate_pdf
        from config_mhs import DOSSIERS_DIR

        conn = get_db_connection()
        ana  = conn.execute("SELECT * FROM ao_analyses WHERE id=?", (analysis_id,)).fetchone()
        rows = conn.execute(
            "SELECT * FROM ao_requirements WHERE analysis_id=?", (analysis_id,)
        ).fetchall()
        conn.close()

        if not ana:
            return jsonify({"error": "Analyse non trouvée"}), 404

        ana_dict = dict(ana)
        metadata = _json.loads(ana_dict.get("metadata_json") or "{}")
        requirements = []
        for r in rows:
            d = dict(r)
            d["evidences"] = _json.loads(d.pop("evidences_json", "[]") or "[]")
            requirements.append(d)

        pdf_dir  = DOSSIERS_DIR / str(ana_dict["tender_id"]) / str(ana_dict["year"])
        pdf_path = pdf_dir / f"fiche_ao_{ana_dict['tender_id']}_{ana_dict['year']}.pdf"

        generate_pdf({"metadata": metadata, "requirements": requirements}, str(pdf_path))

        conn = get_db_connection()
        conn.execute("UPDATE ao_analyses SET pdf_path=? WHERE id=?", (str(pdf_path), analysis_id))
        conn.commit()
        conn.close()

        return jsonify({"success": True, "pdf_path": str(pdf_path)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/agent2/memory", methods=["GET"])
def agent2_memory():
    """Retourne l'historique complet des validations et corrections."""
    try:
        from agent.memory.validation_store import get_all_memory
        return jsonify(get_all_memory())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/corrections", methods=["GET", "POST"])
def api_corrections():
    """Endpoints pour la gestion des corrections humaines validées."""
    try:
        from agent.memory.corrections_memory import load_corrections, add_correction
        if request.method == "GET":
            return jsonify(load_corrections())
        elif request.method == "POST":
            data = request.json or {}
            if not data.get("requirement"):
                return jsonify({"error": "Le champ 'requirement' est obligatoire"}), 400
            saved = add_correction(data)
            return jsonify({"success": True, "correction": saved})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/corrections/<corr_id>", methods=["DELETE"])
def api_delete_correction(corr_id):
    """Supprime une correction par son ID."""
    try:
        from agent.memory.corrections_memory import delete_correction
        success = delete_correction(corr_id)
        if success:
            return jsonify({"success": True, "message": f"Correction {corr_id} supprimée"})
        else:
            return jsonify({"error": "Correction introuvable"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500



if __name__ == "__main__":
    print("Demarrage du serveur API Flask sur http://localhost:5000 ...")
    app.run(host="127.0.0.1", port=5000, debug=True)
