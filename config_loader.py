# config_loader.py
# Charge et expose la configuration globale de l'application MHS.
# Toutes les autres parties du code importent depuis ce module.

import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "mhs_config.json")

def load_config() -> dict:
    """Charge mhs_config.json. Lance une erreur claire si le fichier est absent ou malformé."""
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(
            f"Fichier de configuration introuvable : {CONFIG_PATH}\n"
            "Créez mhs_config.json à la racine du projet."
        )
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Erreur de syntaxe dans mhs_config.json : {e}")

# Singleton chargé une seule fois au démarrage
_cfg = load_config()

# ──────────────────────────────────────────────────────────────────────────────
# Accesseurs pratiques (utilisez-les dans le code au lieu de _cfg directement)
# ──────────────────────────────────────────────────────────────────────────────

def get_active_portails() -> list:
    """Retourne la liste des portails dont 'actif' == true."""
    return [p for p in _cfg.get("portails", []) if p.get("actif", False)]

def get_scraper_config() -> dict:
    return _cfg.get("scraper", {})

def get_db_config() -> dict:
    return _cfg.get("base_de_donnees", {})

def get_nlp_config() -> dict:
    return _cfg.get("nlp", {})

def get_entreprise_config() -> dict:
    return _cfg.get("entreprise", {})

def get_notifications_config() -> dict:
    return _cfg.get("notifications", {})

def get_contact_dce() -> dict:
    """Coordonnées pour le formulaire de téléchargement des DCE."""
    return _cfg.get("contact_dce", {})


if __name__ == "__main__":
    portails = get_active_portails()
    print(f"Portails actifs chargés : {len(portails)}")
    for p in portails:
        print(f"  - {p['nom']} → {p['url']}")
    sc = get_scraper_config()
    print(f"Mots-clés ({len(sc.get('mots_cles', []))}) : {sc.get('mots_cles')}")
    print(f"Fréquence : toutes les {sc.get('frequence_heures')} heures")
    print(f"Limite résultats : {sc.get('limite_resultats')} AO")
