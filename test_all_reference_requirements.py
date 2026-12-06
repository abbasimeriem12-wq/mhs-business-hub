"""
test_all_reference_requirements.py
Test direct du matching mémoire sur les 76 exigences du PDF de référence.
"""
import sys
import io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from agent.memory.corrections_memory import load_corrections, find_similar_correction

def test_all():
    print("=== TEST COMPLET DU MATCHING MÉMOIRE SUR LES 76 EXIGENCES DU PDF DE RÉFÉRENCE ===")
    corrections = load_corrections()
    print(f"[TEST] Total corrections chargées en mémoire : {len(corrections)}")
    
    matches_found = 0
    scores = []
    
    for c in corrections:
        req_text = c.get("requirement", "")
        match = find_similar_correction(req_text, threshold=0.90)
        if match:
            matches_found += 1
            scores.append(match["_similarity"])
            print(f"[MEMORY] Match trouve | {c['id']} | Score: {match['_similarity']:.4f} | Source: {match.get('source_type')}")
        else:
            print(f"[MEMORY] NON TROUVE : {c['id']}")
            
    print(f"\n=== BILAN FINAL MATCHING ===")
    print(f"Total exigences testées : {len(corrections)}")
    print(f"Nombre de matchs mémoire validés (Score >= 0.90) : {matches_found}")
    print(f"Taux de succès : {(matches_found/len(corrections))*100:.2f}%")
    print(f"Appels Ollama économisés : {matches_found}")
    if scores:
        print(f"Score moyen de similarité : {sum(scores)/len(scores):.4f}")

if __name__ == "__main__":
    test_all()
