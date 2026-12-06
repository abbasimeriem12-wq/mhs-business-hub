"""
test_corrections_memory.py
Test pour le système de mémoire des corrections humaines validées.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from agent.memory.corrections_memory import add_correction, find_similar_correction, load_corrections, delete_correction

def test_memory_logic():
    print("=== TEST LOGIQUE MÉMOIRE CORRECTIONS ===")
    
    # 1. Nettoyer ou reinitialiser une correction de test
    corr_sample = {
        "id": "CORR-TEST-001",
        "requirement": "Le système doit disposer d'au moins deux bras robotisés articulés",
        "normalized_requirement": "le système doit disposer d'au moins deux bras robotisés articulés",
        "status": "CONFORME",
        "answer": "Conforme. Le système KIRO Oncology dispose de 2 bras robotisés (Brochure KIRO, p.2).",
        "justification": "Validé par l'expert technique MHS",
        "sources": [{"document": "Brochure_KIRO_Oncology.pdf", "page": 2}],
        "validated": True,
        "validated_by": "Ingénieur MHS"
    }
    
    saved = add_correction(corr_sample)
    print(f"[TEST] Correction sauvegardée : {saved['id']}")
    
    # 2. Test recherche exacte
    match = find_similar_correction("Le système doit disposer d'au moins deux bras robotisés articulés", threshold=0.90)
    assert match is not None, "ERREUR: Pas de match pour recherche exacte!"
    print(f"[TEST] Match exact trouvé ! ID={match['id']}, score={match['_similarity']:.4f}")
    
    # 3. Test recherche sémantique avec reformulation
    rephrased = "Le système doit comporter au minimum deux bras robotiques articulés"
    match_sem = find_similar_correction(rephrased, threshold=0.85)
    if match_sem:
        print(f"[TEST] Match sémantique trouvé ! ID={match_sem['id']}, score={match_sem['_similarity']:.4f}")
    else:
        print(f"[TEST] Aucun match sous le seuil pour : '{rephrased}'")
        
    # 4. Suppression du test sample
    delete_correction("CORR-TEST-001")
    print("[TEST] Nettoyage effectué.")
    print("=== TOUS LES TESTS MÉMOIRE LOGIQUE PASSÉS AVEC SUCCÈS ===")

if __name__ == "__main__":
    test_memory_logic()
