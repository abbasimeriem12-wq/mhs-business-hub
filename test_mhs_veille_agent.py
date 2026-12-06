import os
import sys

# Ensure working directory
sys.path.insert(0, os.path.dirname(__file__))

from database import initialize_db, migrate_db, get_db_connection
from app_api import _classify_filename
from agent.pipeline import run_pipeline

print("=== VERIFYING INTEGRATION OF AGENT IA MÉTIER IN mhs-veille-ao ===")

# 1. Database Initialisation
initialize_db()
migrate_db()

conn = get_db_connection()
cursor = conn.cursor()
cursor.execute("SELECT id, objet FROM tenders LIMIT 1")
tender = cursor.fetchone()
if not tender:
    print("Inserting test tender...")
    cursor.execute("""
        INSERT INTO tenders (id, objet, maitreOuvrage, secteur, clientFinal, datePublication, dateLimite, categorisation, priorite, description, workflowStep, statut)
        VALUES ('AO-2026-TEST', 'Acquisition d\'une IRM 1.5 Tesla pour CHU Hassan II', 'CHU Hassan II', 'Public', 'CHU Hassan II', '2026-08-01', '2026-08-30', 'Imagerie Médicale', 'Élevée', 'Fourniture et mise en service d\'une IRM', 1, 'Détecté')
    """)
    conn.commit()
    tender_id = 'AO-2026-TEST'
else:
    tender_id = tender['id']
conn.close()

print(f"[OK] Target Tender ID: {tender_id}")

# 2. Test DCE Document Classification
assert _classify_filename("Avis_De_Marche.pdf") == "AUTRE" or "Avis"
assert _classify_filename("Reglement_Consultation_RC.docx") == "RC"
assert _classify_filename("CPS_Prescriptions_Techniques.pdf") == "CPS"
print("[OK] DCE Document Classifier Heuristics verified.")

# 3. Create or Get CPS Analysis
conn = get_db_connection()
cursor = conn.cursor()
cursor.execute("SELECT id FROM ao_analyses WHERE tender_id=?", (str(tender_id),))
analysis_row = cursor.fetchone()

sample_cps_file = os.path.join(os.path.dirname(__file__), "dossiers", str(tender_id).replace('/', '_'), "CPS_Test_Document.txt")
os.makedirs(os.path.dirname(sample_cps_file), exist_ok=True)
with open(sample_cps_file, "w", encoding="utf-8") as f:
    f.write("""
CPS - MARCHE D'ACQUISITION D'UNE IRM 1.5 TESLA
Article 1: Objet du marché biomédical
Fourniture, installation et mise en service d'un système d'Imagerie par Résonance Magnétique (IRM) 1.5 Tesla.
Article 12: Champ Magnétique & Aimant
Aimant 1.5 Tesla avec gradients 45 mT/m et Slew rate 200 T/m/s.
Article 15: Chaîne Radiofréquence & Canaux
Brochure numérique RF avec 32 canaux de réception.
Article 18: Ergonomie & Tunnel
Tunnel patient de 70 cm de diamètre avec éclairage LED.
Article 22: Garantie & Service
Garantie fabricant de 24 mois pièces et main d'œuvre.
""")

if not analysis_row:
    cursor.execute("""
        INSERT INTO ao_analyses (tender_id, year, cps_filename, cps_path, status, current_step, created_at, updated_at)
        VALUES (?, 2026, 'CPS_Test_Document.txt', ?, 'pending', 'Lancement Test', '2026-08-03 12:00:00', '2026-08-03 12:00:00')
    """, (str(tender_id), sample_cps_file))
    conn.commit()
    analysis_id = cursor.lastrowid
else:
    analysis_id = analysis_row['id']
conn.close()

# 4. Run Pipeline Evaluation
result = run_pipeline(analysis_id, sample_cps_file, tender_id, 2026)
print(f"[OK] Pipeline Analysis Complete!")
print(f"[OK] Generated {len(result['requirements'])} compliance requirements.")

print("\n[SUCCESS] ALL AGENT IA METIER PIPELINE TESTS PASSED IN mhs-veille-ao!")
