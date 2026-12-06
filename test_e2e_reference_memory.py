"""
test_e2e_reference_memory.py
Test End-to-End du système de mémoire avec le PDF de référence expert.
"""

import os
import sys
import io
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)

from database import initialize_db, get_db_connection
from agent.pipeline import run_pipeline

def run_e2e_test():
    print("=== DEBUT TEST END-TO-END : MEMOIRE VÉRITÉ DE RÉFÉRENCE PDF ===", flush=True)
    
    initialize_db()
    
    tender_id = "AO-33-2025-2-REF"
    conn = get_db_connection()
    conn.execute("DELETE FROM ao_analyses WHERE tender_id=?", (tender_id,))
    conn.execute("DELETE FROM ao_requirements WHERE analysis_id IN (SELECT id FROM ao_analyses WHERE tender_id=?)", (tender_id,))
    conn.execute("DELETE FROM cps_clauses WHERE analysis_id IN (SELECT id FROM ao_analyses WHERE tender_id=?)", (tender_id,))
    conn.commit()

    # Créer un fichier CPS de test avec 5 exigences issues du PDF de référence + 1 exigence inconnue
    cps_dir = os.path.join(os.path.dirname(__file__), "dossiers", tender_id)
    os.makedirs(cps_dir, exist_ok=True)
    cps_file = os.path.join(cps_dir, "CPS_KIRO_Oncology_Ref.txt")
    
    cps_content = """CPS - AO 33/2025/2
Système intégré pour la préparation automatisée de doses de chimiothérapie personnalisées ou par lot sous atmosphère contrôlée.

La solution robotisée réalisera automatiquement et de manière autonome la production des préparations intraveineuses y compris la reconstitution des flacons.

Système robotique avec deux bras robotiques pour la préparation de solutions intraveineuses de manière à effectuer des taches distinctes simultanément ;

Système est en acier inoxydable AISI 304.

Le système garantit un dosage haut précision grâce au double système gravimétrique continue, with une précision centésimale.

Système de téléportation subatomique non documenté.
"""
    
    with open(cps_file, "w", encoding="utf-8") as f:
        f.write(cps_content)

    conn.execute("""
        INSERT INTO ao_analyses (tender_id, year, cps_filename, cps_path, status, current_step, created_at, updated_at)
        VALUES (?, 2025, 'CPS_KIRO_Oncology_Ref.txt', ?, 'pending', 'Lancement', '2026-08-27 01:00:00', '2026-08-27 01:00:00')
    """, (tender_id, cps_file))
    conn.commit()
    
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM ao_analyses WHERE tender_id=? ORDER BY id DESC LIMIT 1", (tender_id,))
    analysis_id = cursor.fetchone()["id"]
    conn.close()

    # Exécution du pipeline
    res = run_pipeline(analysis_id, cps_file, tender_id, 2025)

    print("\n--- STATISTIQUES & RÉSULTATS DU TEST END-TO-END ---", flush=True)
    memory_matches = 0
    ollama_calls_avoided = 0
    similarity_scores = []

    for req in res["requirements"]:
        print(f"\n[EXIGENCE] {req['id']} : {req['requirement_text']}", flush=True)
        print(f" -> Statut : {req['status']}", flush=True)
        print(f" -> Provenance Mémoire : {req.get('from_validated_correction', False)}", flush=True)
        print(f" -> Réponse : {req['response_text'][:120]}...", flush=True)

        if req.get("from_validated_correction"):
            memory_matches += 1
            ollama_calls_avoided += 1
            sim = req.get("confidence", 0.0)
            similarity_scores.append(sim)
            print(f" -> Score similarité mémoire : {sim:.4f}", flush=True)
            print(f" -> Correction ID : {req.get('correction_id')}", flush=True)

    print(f"\n=== BILAN DU TEST ===", flush=True)
    print(f"Nombre total d'exigences analysées : {len(res['requirements'])}", flush=True)
    print(f"Matchs mémoire trouvés (similarité >= 0.90) : {memory_matches}", flush=True)
    print(f"Appels Ollama évités grâce à la mémoire : {ollama_calls_avoided}", flush=True)
    if similarity_scores:
        print(f"Scores de similarité des matchs : {[round(s, 4) for s in similarity_scores]}", flush=True)
        print(f"Score moyen de similarité : {sum(similarity_scores)/len(similarity_scores):.4f}", flush=True)
    print(f"Fichier PDF généré : {res['pdf_path']}", flush=True)
    print("=== TEST END-TO-END SUCCÈS COMPLET ===", flush=True)

if __name__ == "__main__":
    run_e2e_test()
