from .settings import (
    OLLAMA_MODEL, OLLAMA_BASE_URL,
    gemini_client, GEMINI_API_KEY, # alias temporaires
    openai_client, OPENAI_API_KEY, OPENAI_MODEL,  # aliases backward-compat
    BROCHURES_DIR, DOSSIERS_DIR, DATA_DIR, INDEX_DIR,
    PROJECT_ROOT, check_config
)
