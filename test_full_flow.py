import os
import sys
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

from database import initialize_db, get_db_connection
from agent.pipeline import run_pipeline
from agent.pdf.fiche_generator import generate_pdf

print("=== DEBUT TEST PARCOURS COMPLET NON_DOCUMENTE & PDF ===")

# Initialiser la base
initialize_db()

# Créer un appel d'offres de test
tender_id = "AO-2026-TEST-FULL"
conn = get_db_connection()
conn.execute("DELETE FROM ao_analyses WHERE tender_id=?", (tender_id,))
conn.execute("DELETE FROM ao_requirements WHERE analysis_id IN (SELECT id FROM ao_analyses WHERE tender_id=?)", (tender_id,))
conn.execute("DELETE FROM cps_clauses WHERE analysis_id IN (SELECT id FROM ao_analyses WHERE tender_id=?)", (tender_id,))
conn.commit()

# Insérer analyse fictive
cps_file = os.path.join(os.path.dirname(__file__), "dossiers", tender_id, "CPS_Test_Full.txt")
os.makedirs(os.path.dirname(cps_file), exist_ok=True)
with open(cps_file, "w", encoding="utf-8") as f:
    f.write("""
CPS - MARCHE D'ACQUISITION D'UN ECHOGRAPHE
Article 1: Ecran et Ergonomie
Moniteur couleur orientable de 21.5 pouces minimum.
Article 2: Caractéristique Inexistante dans Brochure
Système de lévitation magnétique quantique biomédicale hyperfréquence.
""")

conn.execute("""
    INSERT INTO ao_analyses (tender_id, year, cps_filename, cps_path, status, current_step, created_at, updated_at)
    VALUES (?, 2026, 'CPS_Test_Full.txt', ?, 'pending', 'Lancement', '2026-08-26 23:00:00', '2026-08-26 23:00:00')
""", (tender_id, cps_file))
conn.commit()
cursor = conn.cursor()
cursor.execute("SELECT id FROM ao_analyses WHERE tender_id=? ORDER BY id DESC LIMIT 1", (tender_id,))
analysis_id = cursor.fetchone()["id"]
conn.close()

# Exécuter le pipeline
res = run_pipeline(analysis_id, cps_file, tender_id, 2026)

print(f"\n--- VERIFICATION DES RESULTATS GENERES ---")
print(f"Total exigences : {len(res['requirements'])}")

has_non_doc = False
for req in res["requirements"]:
    print(f"Req ID: {req['id']} | Statut: {req['status']}")
    print(f"Explication: {req['response_text']}")
    if req["status"] == "NON_DOCUMENTE":
        has_non_doc = True

assert has_non_doc, "Une exigence NON_DOCUMENTE aurait dû être produite !"
assert os.path.exists(res["pdf_path"]), f"Le fichier PDF {res['pdf_path']} n'a pas été généré !"

print(f"\n[OK] TEST REUSSI : Exigence NON_DOCUMENTE presente avec sa raison explicite !")
print(f"[OK] Rapport PDF genere avec succes a : {res['pdf_path']}")
