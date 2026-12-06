# nlp_engine.py - Traitement automatique du langage (spaCy & Sentence-Transformers)

import re

# Fallback intelligent si spacy et sentence-transformers ne sont pas encore installés localement
HAS_NLP_LIBS = False
try:
    import spacy
    from sentence_transformers import SentenceTransformer, util
    # Charger les modèles
    try:
        nlp = spacy.load("fr_core_news_sm")
        model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
        HAS_NLP_LIBS = True
    except Exception as e:
        print(f"Modèles spaCy ou SentenceTransformer non disponibles : {e}. Repli sur les algorithmes locaux.")
except ImportError:
    print("Modules spaCy ou sentence_transformers manquants. Repli sur les algorithmes locaux.")

# Mots-clés par défaut des activités MHS pour l'algorithme de repli
ACTIVITY_KEYWORDS = {
    "Bloc opératoire": ["seringue", "gant", "suture", "champ opératoire", "chirurgie", "bloc", "stérile", "usage unique", "consommable", "dispositif médical"],
    "Consommables labo": ["réactif", "tube de prélèvement", "pipette", "laboratoire", "pcr", "analyse", "biochimie", "prélèvement"],
    "Radiologie": ["radiographie", "imagerie", "échographe", "capteur plan", "rayon x", "numérique", "ultrason", "scanner"],
    "Anesthésie": ["respirateur", "ventilation", "anesthésie", "réanimation", "moniteur", "gaz"],
    "Stérilisation": ["autoclave", "stérilisateur", "stérilisation", "thermique"],
    "Équipements médicaux": ["lit médicalisé", "lit d'hospitalisation", "lit électrique", "matelas anti-escarres", "potence", "fauteuil"],
    "Pharmaceutique": ["médicament", "antibiotique", "soluté", "sérum", "perfusion", "injectable"],
    "Consommables spécialisés": ["dialyseur", "hémodialyse", "ligne à sang", "fistule", "bicarbonate", "dialyse"]
}

def calculate_semantic_similarity(tender_text, catalogue_items):
    """
    Calcule le score de similarité cosinus maximal entre le texte de l'AO 
    et les descriptions des produits du catalogue MHS.
    """
    if not catalogue_items:
        return 30

    if HAS_NLP_LIBS:
        try:
            # Encodage sémantique avec Sentence-Transformers
            tender_emb = model.encode(tender_text, convert_to_tensor=True)
            max_score = 0.0
            
            for item in catalogue_items:
                item_desc = f"{item['produit']} {item['description']}"
                item_emb = model.encode(item_desc, convert_to_tensor=True)
                similarity = util.cos_sim(tender_emb, item_emb).item()
                if similarity > max_score:
                    max_score = similarity
            
            # Normaliser le score entre 0 et 100
            score_percentage = int(max_score * 100)
            # Limiter entre 15% et 98% pour réalisme
            return max(min(score_percentage, 98), 15)
        except Exception as e:
            print(f"Erreur calcul sémantique réel : {e}. Repli sur les mots-clés.")

    # Algorithme de repli (Jaccard / Keyword matching)
    clean_text = tender_text.lower()
    max_match = 0
    
    for category, keywords in ACTIVITY_KEYWORDS.items():
        matches = sum(1 for word in keywords if word.lower() in clean_text)
        if matches > max_match:
            max_match = matches
            
    if max_match == 0:
        return 20
        
    score = 45 + (max_match * 10)
    return min(score, 98)

def extract_entities_with_spacy(text):
    """
    Simule ou réalise l'extraction d'entités (Dates, Budgets, Lots)
    à partir du texte du CPS avec spaCy ou expressions régulières.
    """
    entities = {
        "dates": [],
        "budgets": []
    }
    
    # 1. Extraction par spaCy (si dispo)
    if HAS_NLP_LIBS:
        try:
            doc = nlp(text)
            for ent in doc.ents:
                if ent.label_ in ["DATE"]:
                    entities["dates"].append(ent.text)
                elif ent.label_ in ["MONEY", "AMOUNT"] or "DH" in ent.text or "MAD" in ent.text:
                    entities["budgets"].append(ent.text)
        except Exception as e:
            print(f"Erreur d'extraction d'entités spaCy : {e}")

    # 2. Extraction robuste par Regex (en complément / repli)
    # Extraire les dates au format JJ/MM/AAAA
    date_pattern = r'\b\d{2}/\d{2}/\d{4}\b'
    dates_found = re.findall(date_pattern, text)
    entities["dates"].extend(dates_found)

    # Extraire les budgets exprimés en DH, MAD ou Dirhams (ex: 250 000 DH, 1.200.000 MAD)
    budget_pattern = r'\b\d+[\s\.]?\d*[\s\.]?\d*\s?(?:DH|MAD|Dirhams|MAD)\b'
    budgets_found = re.findall(budget_pattern, text)
    entities["budgets"].extend(budgets_found)

    # Nettoyer et dédoublonner
    entities["dates"] = list(set(entities["dates"]))
    entities["budgets"] = list(set(entities["budgets"]))

    return entities

if __name__ == "__main__":
    test_text = "Acquisition de consommables pour dialyse péritonéale d'un budget de 750000 DH avant le 18/08/2026."
    print("Test d'extraction d'entités :")
    print(extract_entities_with_spacy(test_text))
