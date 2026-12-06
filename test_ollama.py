import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from agent.llm import call_llm

print("=== TEST DIRECT LLM OLLAMA ===")
try:
    response = call_llm(
        system_prompt="Tu es un assistant de test.",
        user_content="Réponds uniquement avec le mot 'SUCCÈS'.",
        json_mode=False
    )
    print("\n--- REPONSE OLLAMA ---")
    print(response)
    print("----------------------")
except Exception as e:
    print(f"Erreur: {e}")
