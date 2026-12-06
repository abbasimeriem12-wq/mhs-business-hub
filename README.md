# MHS Business Hub

Plateforme interne de **veille, de qualification et d'aide à la réponse aux appels d'offres** pour MHS (Morocco Healthcare Supplier).

Elle collecte les avis du portail marchespublics.gov.ma, calcule un score de compatibilité avec le catalogue MHS, affecte chaque AO à un commercial, puis assiste l'analyse du CPS avec un agent IA **local** (Ollama), en citant le document source et la page.

> Projet de fin d'année – EMSI, filière Science des Données et IA – Meriem ABBASI (5IASD G31).

---

## 1. Environnement technique

| Élément | Valeur |
|---|---|
| Système | Windows 10/11 (développé sous Windows) ; Linux/macOS possible |
| Python | 3.10 à 3.12 recommandé. Le projet a été développé avec Python 3.14 (fichiers `cpython-314`) : si l'installation de `torch`/`spacy` échoue, utiliser 3.12 |
| RAM | 16 Go recommandés (modèle de 7 milliards de paramètres) ; 8 Go minimum, lent |
| Espace disque | ≈ 10 Go libres (PyTorch, modèles, Chromium) |
| Réseau | Internet requis à l'installation et pour le scraping |
| GPU | Facultatif |

## 2. Dépendances

**Python** (`requirements.txt`) :

```
flask>=2.2.0
playwright>=1.25.0
spacy>=3.4.0
sentence-transformers>=2.2.0
```

**Hors pip :**

| Composant | Rôle | Installation |
|---|---|---|
| Chromium (Playwright) | scraping du portail | `playwright install chromium` |
| Ollama | exécution locale du LLM | ollama.com |
| Modèle `qwen2.5:7b` (≈ 4,7 Go) | agent IA (modèle par défaut) | `ollama pull qwen2.5:7b` |
| Modèle spaCy français | extraction d'entités | `python -m spacy download fr_core_news_md` *(à confirmer selon `nlp_engine.py`)* |
| `paraphrase-multilingual-MiniLM-L12-v2` | similarité sémantique | téléchargé automatiquement au premier lancement (Internet requis) |
| Open WebUI *(facultatif)* | interface de test d'Ollama | `localhost:3000` |
| n8n *(facultatif)* | planification et notification | n8n.io |

## 3. Installation

```powershell
# 1. Récupérer le projet
git clone https://github.com/abbasimeriem12-wq/mhs-business-hub.git
cd mhs-business-hub

# 2. Environnement virtuel
python -m venv venv
venv\Scripts\Activate.ps1          # Linux/macOS : source venv/bin/activate

# 3. Dépendances
pip install -r requirements.txt
playwright install chromium
python -m spacy download fr_core_news_md

# 4. IA locale
ollama pull qwen2.5:7b
```

> PowerShell bloque l'activation ? `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## 4. Configuration

La configuration est dans `config-mhs/settings.py` et se surcharge par **variables d'environnement** (voir `credentials_registry.md`) :

| Variable | Défaut | Rôle |
|---|---|---|
| `OLLAMA_MODEL` | `qwen2.5:7b` | modèle utilisé par l'agent |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | adresse d'Ollama |
| `OLLAMA_TIMEOUT` | `30` | délai d'attente (secondes) |

Ne jamais écrire de clé ou de mot de passe dans le code. Utiliser un fichier `.env` (exclu par `.gitignore`).

## 5. Lancement

```powershell
ollama list                 # vérifier que qwen2.5:7b est présent
python app_api.py
```

Ouvrir l'adresse affichée dans le terminal (en général `http://127.0.0.1:5000`). Arrêt : `Ctrl+C`.

## 6. Utilisation

1. **Se connecter** à l'interface (compte administrateur ou commercial).
2. **Appels d'offre** → lancer la synchronisation : les nouveaux avis sont collectés, notés (score) et affectés (round-robin).
3. Contrôler le score et la priorité (Élevée ≥ 80, Moyenne ≥ 60, Faible sinon).
4. Ouvrir un AO → **Générer la réponse** → téléverser le DCE (.pdf, .docx, .doc, .xlsx).
5. **Lancer l'analyse automatique** : extraction des exigences du CPS, conformité avec le catalogue, proposition de réponses avec document et page.
6. **Relire, corriger, valider** : les corrections alimentent la Mémoire IA.
7. Générer la fiche PDF puis faire avancer l'AO : Détecté → Analysé → Préparation → Validation → Déposé.

### Route API principales

| Route | Méthode | Rôle |
|---|---|---|
| `/api/tenders` | GET | liste des AO |
| `/api/tenders/<id>/step` | POST | étape du workflow |
| `/api/sync` | POST | lance le scraping |
| `/api/users` | GET/POST/DELETE | utilisateurs |
| `/api/catalog` | GET/POST | catalogue produits |
| `/api/won`, `/api/lost` | GET/POST | résultats |

## 7. Automatisation n8n (facultatif)

Le fichier `workflow_n8n_mhs.json` planifie la veille chaque matin (lun–ven 07:00), appelle `POST /api/sync`, garde les AO dont le score dépasse un seuil, fait résumer chacun par Ollama puis envoie un e-mail.

1. Lancer l'application Flask et Ollama.
2. Dans n8n : **Workflows → Import from file** → `workflow_n8n_mhs.json`.
3. Ouvrir le nœud **Config** : régler `apiUrl`, `ollamaUrl`, `ollamaModel`, `seuilScore`, `destinataire`. *Si n8n tourne dans Docker, remplacer `localhost` par `host.docker.internal`.*
4. Créer le credential **SMTP MHS** (voir `credentials_registry.md`) et l'associer au nœud d'e-mail.
5. Cliquer **Execute workflow** (déclencheur manuel) pour tester, puis activer le workflow.

> Les noms de champs lus dans la réponse de `/api/sync` (objet, score, commercial…) sont des hypothèses : adapter le nœud *Garder les AO à forte priorité* si besoin.

## 8. Structure du projet

```
app_api.py            serveur Flask et routes REST
scraper_gov.py        collecte sur marchespublics.gov.ma (Playwright)
nlp_engine.py         score de similarité, extraction d'entités
database.py           base SQLite et données initiales
llm.py                appel à Ollama
agent/memory/         mémoire des corrections validées
config_mhs.py         pont d'import vers config-mhs/settings.py
config-mhs/           configuration (variables d'environnement)
index.html, app.js, styles.css   interface web
import_reference_pdf.py, test_*.py   import de références et tests
```

Dossiers non versionnés (voir `.gitignore`) : `venv/`, `dossiers/` (DCE réels), `debug_screenshots/`, `*.db`.

## 9. Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `ModuleNotFoundError` | venv non activé / installation incomplète | activer le venv, relancer `pip install -r requirements.txt` |
| Échec d'installation de `torch` ou `spacy` | Python trop récent | utiliser Python 3.12 |
| Connexion refusée sur le port 11434 | Ollama arrêté | lancer Ollama / `ollama serve` |
| Modèle introuvable | modèle non téléchargé | `ollama pull qwen2.5:7b` |
| Le scraping ne renvoie rien | portail modifié ou indisponible | mettre à jour les sélecteurs dans `scraper_gov.py` ; le mode de repli assure la continuité |
| Résultats imprécis | modèles spaCy/Sentence-Transformers absents | les installer (repli par mots-clés, moins précis) |
| Délai dépassé | machine lente | augmenter `OLLAMA_TIMEOUT` |
| n8n n'atteint pas Flask | n8n dans Docker | utiliser `host.docker.internal` |

## 10. Limites connues

- Les sélecteurs de scraping dépendent de la structure HTML du portail.
- Authentification simple (hachage des mots de passe et sessions à renforcer).
- Un CPS scanné (image) nécessite un OCR préalable.
- Toute réponse générée doit être validée par un humain avant utilisation.
