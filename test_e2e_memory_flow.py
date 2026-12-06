"""
test_e2e_memory_flow.py
Test d'intégration complet pour l'analyse automatique avec mémoire des 76 corrections validées.
"""

import os
import sys
import io
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)

from database import initialize_db, get_db_connection
from agent.pipeline import run_pipeline

def run_test():
    print("=== TEST PARCOURS MEMOIRE DES 76 CORRECTIONS VALIDÉES ET TIMEOUT OLLAMA ===", flush=True)
    
    initialize_db()
    
    tender_id = "AO-2026-TEST-CPES"
    conn = get_db_connection()
    conn.execute("DELETE FROM ao_analyses WHERE tender_id=?", (tender_id,))
    conn.execute("DELETE FROM ao_requirements WHERE analysis_id IN (SELECT id FROM ao_analyses WHERE tender_id=?)", (tender_id,))
    conn.execute("DELETE FROM cps_clauses WHERE analysis_id IN (SELECT id FROM ao_analyses WHERE tender_id=?)", (tender_id,))
    conn.commit()

    cps_dir = os.path.join(os.path.dirname(__file__), "dossiers", tender_id)
    os.makedirs(cps_dir, exist_ok=True)
    cps_file = os.path.join(cps_dir, "CPES_Test.txt")
    
    cps_content = """
    CAHIER DES PRESCRIPTIONS TECHNIQUES (CPES) - AO 2026
    
    Exigence 1: Système intégré pour la préparation automatisée de doses de chimiothérapie personnalisées ou par lot sous atmosphère contrôlée.
    Exigence 2: Le robot est autonome et non dépendant de l'utilisateur avec capacité de 8 préparations sans intervention humaine.
    Exigence 3: Système robotique avec deux bras robotiques pour la préparation de solutions intraveineuses de manière à effectuer des taches distinctes simultanément ;
    Exigence 4: Système est en acier inoxydable AISI 304.
    Exigence 5: Spécification hyper-spécifique inconnue sans aucune correspondance mémoire.
    """
    
    with open(cps_file, "w", encoding="utf-8") as f:
        f.write(cps_content)

    conn.execute("""
        INSERT INTO ao_analyses (tender_id, year, cps_filename, cps_path, status, current_step, created_at, updated_at)
        VALUES (?, 2026, 'CPES_Test.txt', ?, 'pending', 'Lancement', '2026-08-27 11:30:00', '2026-08-27 11:30:00')
    """, (tender_id, cps_file))
    conn.commit()
    
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM ao_analyses WHERE tender_id=? ORDER BY id DESC LIMIT 1", (tender_id,))
    analysis_id = cursor.fetchone()["id"]
    conn.close()

    print(f"[TEST] Lancement de l'analyse (ID: {analysis_id})...", flush=True)
    res = run_pipeline(analysis_id, cps_file, tender_id, 2026)

    print("\n=== VÉRIFICATION DES RÉSULTATS D'ANALYSE ===", flush=True)
    print(f"Total exigences traitées : {len(res['requirements'])}", flush=True)
    
    memory_matches = 0
    for req in res["requirements"]:
        from_mem = req.get("from_validated_correction", False)
        print(f"Exigence: {req['id']} | Statut: {req['status']} | Mémoire: {from_mem} | Confiance: {req.get('confidence', 0.0):.2f}", flush=True)
        print(f"  Réponse: {req['response_text'][:100]}...", flush=True)
        if from_mem:
            memory_matches += 1

    print(f"\n[STATISTIQUES] Matchs mémoire utilisés sans Ollama : {memory_matches}/{len(res['requirements'])}", flush=True)
    assert memory_matches >= 3, f"Au moins 3 exigences auraient dû être extraites depuis la mémoire des corrections ! (obtenu: {memory_matches})"
    assert os.path.exists(res["pdf_path"]), f"Le fichier PDF {res['pdf_path']} doit exister !"

    print(f"\n[OK] Fichier PDF généré avec succès : {res['pdf_path']}", flush=True)
    print("=== TOUS LES TESTS PARCOURS MÉMOIRE & PIPELINE ONT RÉUSSI ===", flush=True)

if __name__ == "__main__":
    run_test()
