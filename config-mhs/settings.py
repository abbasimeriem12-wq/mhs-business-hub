# config-mhs/settings.py
# Point d'entrée unique pour toute la configuration du projet MHS.
# Charge la clé Gemini depuis config-mhs/.env — jamais depuis le code source.

import os
from pathlib import Path
from dotenv import load_dotenv

# Chemin absolu vers config-mhs/.env
ENV_FILE = Path(__file__).parent / ".env"

if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE, override=False)
else:
    raise FileNotFoundError(
        f"Fichier de configuration manquant : {ENV_FILE}\n"
        "Copiez config-mhs/.env.example vers config-mhs/.env et renseignez vos clés."
    )

# ── Configuration Ollama ──────────────────────────────────────────────────────
OLLAMA_MODEL: str = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_BASE_URL: str = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_TIMEOUT: int = int(os.environ.get("OLLAMA_TIMEOUT", "30"))

# (Optionnel) Clé Gemini conservée temporairement si existante, pour ne pas casser d'autres usages
GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY", "")

# ── Compatibilité ascendante (anciens imports) ────────────────────────────────
# Ces alias permettent de ne pas casser le code existant qui importe OPENAI_*
OPENAI_API_KEY = ""   # Désactivé — on utilise Ollama
OPENAI_MODEL   = OLLAMA_MODEL

# ── Dossiers ──────────────────────────────────────────────────────────────────
# Racine du projet (dossier parent de config-mhs/)
PROJECT_ROOT = Path(__file__).parent.parent

env_brochures = os.environ.get("BROCHURES_DIR", "")
if env_brochures and Path(env_brochures).exists():
    BROCHURES_DIR = Path(env_brochures)
elif (PROJECT_ROOT / "data" / "brochures").exists():
    BROCHURES_DIR = PROJECT_ROOT / "data" / "brochures"
else:
    BROCHURES_DIR = Path(r"C:\Users\abbas\Documents\brochures")

DOSSIERS_DIR: Path = PROJECT_ROOT / "dossiers"
DATA_DIR: Path     = PROJECT_ROOT / "data"
INDEX_DIR: Path    = PROJECT_ROOT / "data" / "agent_index"

# Créer les dossiers s'ils n'existent pas
for d in [DOSSIERS_DIR, DATA_DIR, INDEX_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Client LLM ────────────────────────────────────────────────────────────────
# Plus de client cloud, on utilise des appels HTTP directs vers Ollama
gemini_client = None
openai_client = None

# ── Vérification au démarrage ─────────────────────────────────────────────────
def check_config() -> dict:
    """Retourne le statut de configuration (appelé par l'API Flask /api/agent2/config)."""
    return {
        "ollama_base_url":     OLLAMA_BASE_URL,
        "ollama_model":        OLLAMA_MODEL,
        "brochures_dir":       str(BROCHURES_DIR),
        "brochures_dir_exists": BROCHURES_DIR.exists(),
        "brochures_count":     len(list(BROCHURES_DIR.glob("*.pdf"))) if BROCHURES_DIR.exists() else 0,
        "index_dir":           str(INDEX_DIR),
        "project_root":        str(PROJECT_ROOT),
    }

if __name__ == "__main__":
    import json
    print(json.dumps(check_config(), indent=2, ensure_ascii=False))
