# config_mhs.py
# Alias d'import — redirige vers config-mhs/settings.py
# Python ne peut pas importer un dossier avec un tiret, donc ce fichier sert de pont.

import importlib.util
import sys
import os

_settings_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config-mhs", "settings.py")
_spec = importlib.util.spec_from_file_location("config_mhs_impl", _settings_path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

# Exporter tous les attributs publics — Ollama
OLLAMA_MODEL    = _mod.OLLAMA_MODEL
OLLAMA_BASE_URL = _mod.OLLAMA_BASE_URL
OLLAMA_TIMEOUT  = getattr(_mod, 'OLLAMA_TIMEOUT', 30)

# Compatibilité ascendante (conservée temporairement)
gemini_client  = _mod.gemini_client
GEMINI_API_KEY = _mod.GEMINI_API_KEY
openai_client  = _mod.openai_client
OPENAI_API_KEY = _mod.OPENAI_API_KEY
OPENAI_MODEL   = _mod.OPENAI_MODEL

# Autres paramètres communs
BROCHURES_DIR  = _mod.BROCHURES_DIR
DOSSIERS_DIR   = _mod.DOSSIERS_DIR
DATA_DIR       = _mod.DATA_DIR
INDEX_DIR      = _mod.INDEX_DIR
PROJECT_ROOT   = _mod.PROJECT_ROOT
check_config   = _mod.check_config
