# Test de transférabilité – MHS Business Hub

> **À compléter après le test réel.** Les cases entre crochets sont à remplir avec ce qui s'est réellement passé. Ne pas remplir avant d'avoir fait le test.

## 1. Préparation

- **Testeur :** [prénom / profil : niveau en Python, expérience IA]
- **Date et durée :** [ ]
- **Machine du testeur :** [système, RAM, Python déjà installé ?]
- **Documents fournis :** `README.md`, `architecture_mhs.png`, `credentials_registry.md`, `workflow_n8n_mhs.json`, le dépôt GitHub (accès accordé en lecture).
- **Règle :** je n'aide pas, je n'observe pas l'écran, je ne réponds qu'aux questions posées par écrit (et je les note).

## 2. Mission donnée au testeur

1. Installer le projet à partir du README seul.
2. Lancer l'application et ouvrir l'interface.
3. Lancer une synchronisation et lire le score d'un AO.
4. Téléverser un CPS d'exemple et lancer l'analyse.
5. *(Facultatif)* Importer le workflow n8n et l'exécuter en mode manuel.

## 3. Grille d'observation

| Étape | Temps prévu | Temps réel | Réussi ? | Blocage rencontré | Solution / correction du document |
|---|---|---|---|---|---|
| Cloner le dépôt | 2 min | [ ] | [ ] | [ ] | [ ] |
| Créer le venv, installer les dépendances | 15 min | [ ] | [ ] | [ ] | [ ] |
| Installer Chromium et le modèle spaCy | 5 min | [ ] | [ ] | [ ] | [ ] |
| Installer Ollama et télécharger qwen2.5:7b | 15 min | [ ] | [ ] | [ ] | [ ] |
| Lancer `python app_api.py` | 2 min | [ ] | [ ] | [ ] | [ ] |
| Synchroniser et lire le score | 5 min | [ ] | [ ] | [ ] | [ ] |
| Analyser un CPS | 10 min | [ ] | [ ] | [ ] | [ ] |
| Importer et exécuter le workflow n8n | 15 min | [ ] | [ ] | [ ] | [ ] |

## 4. Points de friction à surveiller (hypothèses à confirmer)

- Version de Python trop récente pour `torch`/`spacy`.
- Téléchargements volumineux : PyTorch, modèle Ollama (≈ 4,7 Go), modèle d'embeddings au premier lancement.
- Politique d'exécution PowerShell qui bloque l'activation du venv.
- `localhost` inaccessible depuis n8n s'il tourne dans Docker.
- Compte administrateur initial inconnu du testeur.
- Nom du modèle spaCy non précisé dans le README.

## 5. Questionnaire au testeur

1. À quel moment avez-vous failli abandonner ?
2. Quelle phrase du README était ambiguë ou manquante ?
3. Le schéma d'architecture vous a-t-il aidé à comprendre ? Qu'y manquait-il ?
4. Avez-vous compris à quoi servent les credentials sans m'écrire ?
5. Comment noteriez-vous la documentation (1 à 5) et pourquoi ?
6. Pourriez-vous utiliser l'outil seul demain ?

## 6. Réflexion sur l'expérience (à rédiger)

Structure suggérée, à compléter avec votre vécu :

- **Résultat :** le testeur a-t-il réussi seul ? en combien de temps (réel / prévu) ? [ ]
- **Ce qui a bien fonctionné :** [ ]
- **Ce qui a bloqué, et la cause :** [ ] *(documentation incomplète, dépendance cachée, configuration locale…)*
- **Corrections apportées après le test :** [ ] *(chaque blocage → une ligne modifiée dans le README ou le registre)*
- **Ce que j'avais considéré comme évident et qui ne l'était pas :** [ ]
- **Ce qui est transférable tel quel / ce qui dépend de ma machine :** [ ]
- **Conclusion :** l'automatisation est-elle réellement transférable ? Qu'ajouterais-je (script d'installation, Docker, vidéo) ? [ ]
