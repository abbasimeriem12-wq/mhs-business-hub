"""
agent/llm.py
Client LLM centralisé pour tout le pipeline Agent IA MHS.
Utilise l'API locale Ollama.
"""
import json
import sys
import requests
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config_mhs import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT


def call_llm(system_prompt: str, user_content: str, json_mode: bool = True, timeout: int = OLLAMA_TIMEOUT) -> dict | str:
    """
    Appelle Ollama avec un system prompt et un contenu utilisateur.
    
    Args:
        system_prompt: Instructions système
        user_content: Contenu de la requête utilisateur
        json_mode: Si True, demande une réponse JSON et retourne un dict parsé.
                   Si False, retourne le texte brut.
        timeout: Délai d'expiration de la requête HTTP en secondes.
    
    Returns:
        dict si json_mode=True, str sinon.
    
    Raises:
        Exception si l'appel échoue ou dépasse le délai d'attente.
    """
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    
    full_prompt = f"{system_prompt}\n\n{user_content}"
    
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "temperature": 0.0
        }
    }
    
    if json_mode:
        payload["format"] = "json"
        
    try:
        print(f"\n[Ollama LLM] Requete envoyee vers {url}")
        print(f"[Ollama LLM] Modele utilise : {OLLAMA_MODEL}")
        print(f"[Ollama LLM] Format attendu : {'JSON' if json_mode else 'Texte'} (Timeout: {timeout}s)")
        
        response = requests.post(url, json=payload, timeout=timeout)
        response.raise_for_status()
        result = response.json()
        
        raw_text = result.get("response", "").strip()
        
        if not json_mode:
            return raw_text
            
        return json.loads(raw_text)
    except requests.exceptions.Timeout:
        print(f"[Ollama LLM] TIMEOUT dépassé ({timeout}s) pour l'appel à {url}")
        raise TimeoutError(f"Ollama local n'a pas répondu dans le délai de {timeout}s.")
    except Exception as e:
        raise RuntimeError(f"Erreur lors de l'appel à Ollama: {e}")

# Garder un alias temporaire pour compatibilité
call_gemini = call_llm
