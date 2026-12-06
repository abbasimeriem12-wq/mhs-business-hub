import json
import subprocess
import os
import sys
from datetime import datetime, timedelta

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "mhs_config.json")
LAST_RUN_FILE = os.path.join(os.path.dirname(__file__), "last_run.txt")

def get_frequency_hours():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
            return config.get("scraper", {}).get("frequence_heures", 12)
    except Exception as e:
        print(f"[{datetime.now()}] Erreur lecture config : {e}")
        return 12  # Valeur par défaut

def should_run(freq_hours):
    # Si le fichier last_run n'existe pas, on doit s'exécuter
    if not os.path.exists(LAST_RUN_FILE):
        return True
    
    try:
        with open(LAST_RUN_FILE, "r") as f:
            last_run_str = f.read().strip()
        
        last_run = datetime.fromisoformat(last_run_str)
        next_run = last_run + timedelta(hours=freq_hours)
        
        # On vérifie si l'heure actuelle a dépassé la prochaine exécution prévue
        return datetime.now() >= next_run
    except Exception as e:
        print(f"[{datetime.now()}] Erreur lecture dernière exécution : {e}")
        return True

def run_scraper():
    print(f"[{datetime.now()}] Lancement automatique de scraper_gov.py (via Task Scheduler)...")
    try:
        # Exécute le scraper
        script_path = os.path.join(os.path.dirname(__file__), "scraper_gov.py")
        subprocess.run([sys.executable, script_path], check=True, cwd=os.path.dirname(__file__))
        
        # Met à jour la date de dernière exécution
        with open(LAST_RUN_FILE, "w") as f:
            f.write(datetime.now().isoformat())
            
        print(f"[{datetime.now()}] Scraping terminé avec succès.")
    except subprocess.CalledProcessError as e:
        print(f"[{datetime.now()}] Erreur lors de l'exécution du scraper : {e}")
    except Exception as e:
        print(f"[{datetime.now()}] Erreur inattendue : {e}")

if __name__ == "__main__":
    # Cette version du script est conçue pour être lancée fréquemment (ex: toutes les heures)
    # par le Planificateur de Tâches Windows.
    freq_hours = get_frequency_hours()
    
    if should_run(freq_hours):
        run_scraper()
    else:
        print(f"[{datetime.now()}] Pas encore le moment de scraper. Fréquence réglée à {freq_hours}h.")
