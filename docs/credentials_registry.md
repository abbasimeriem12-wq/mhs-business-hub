# Registre des credentials et des variables – MHS Business Hub

Principe : **aucun secret dans le code ni dans Git**. Les valeurs sont saisies sur chaque machine (variables d'environnement, fichier `.env` ignoré par Git, ou credentials n8n).

## 1. Services utilisés

| Service | Usage | Type d'identifiant | Droits requis | Obligatoire ? |
|---|---|---|---|---|
| **Ollama** (local) | exécuter qwen2.5:7b | aucun (accès local, port 11434) | accès réseau local uniquement | Oui (agent IA) |
| **marchespublics.gov.ma** | source des avis d'AO | aucun (portail public) | lecture seule, respect des conditions d'utilisation | Oui (collecte) |
| **API Flask MHS** | interface et API | comptes applicatifs (administrateur / commercial) dans la base | rôle administrateur pour gérer utilisateurs et catalogue | Oui |
| **SMTP** (e-mail, via n8n) | e-mail de synthèse | compte e-mail + **mot de passe d'application** | envoi uniquement, aucun accès à la boîte de réception | Non (n8n) |
| **n8n** | planification | compte local n8n | accès à l'éditeur de workflows | Non |
| **Open WebUI** | tests d'Ollama | compte local | aucun droit externe | Non |
| **Gemini / OpenAI** | repli historique, conservé « pour compatibilité » dans `config_mhs.py` | clé d'API | appels au modèle uniquement | **Non** si Ollama fonctionne |
| **GitHub** | dépôt du code | compte + token personnel (push) | scope `repo` | Non (développement) |

## 2. Variables

| Variable | Où | Défaut | Description |
|---|---|---|---|
| `OLLAMA_MODEL` | environnement | `qwen2.5:7b` | modèle Ollama |
| `OLLAMA_BASE_URL` | environnement | `http://localhost:11434` | URL d'Ollama |
| `OLLAMA_TIMEOUT` | environnement | `30` | délai d'attente (s) |
| `GEMINI_API_KEY` | environnement / `.env` | vide | uniquement si le repli Gemini est utilisé *(nom à confirmer dans `settings.py`)* |
| `OPENAI_API_KEY` | environnement / `.env` | vide | uniquement si le repli OpenAI est utilisé *(nom à confirmer)* |
| `apiUrl`, `ollamaUrl`, `ollamaModel`, `seuilScore`, `destinataire` | nœud **Config** de n8n | voir le workflow | paramètres du workflow n8n |

Exemple de fichier `.env` (ne jamais le déposer sur GitHub) :

```
OLLAMA_MODEL=qwen2.5:7b
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TIMEOUT=60
```

## 3. Créer les connexions sur une nouvelle machine

### Ollama
1. Installer Ollama (ollama.com), le lancer.
2. `ollama pull qwen2.5:7b` puis `ollama list` pour vérifier.
3. Tester : `ollama run qwen2.5:7b "Bonjour"`.
4. Aucun identifiant à créer.

### Variables d'environnement (Windows PowerShell)
```powershell
$env:OLLAMA_MODEL = "qwen2.5:7b"
$env:OLLAMA_TIMEOUT = "60"
# permanent : setx OLLAMA_TIMEOUT 60
```

### Compte applicatif MHS
1. Lancer `python app_api.py`.
2. Se connecter avec le compte administrateur initial *(fourni séparément, jamais dans le dépôt)*.
3. Menu **Utilisateurs → Ajouter un utilisateur** : nom, e-mail, rôle, disponibilité.

### SMTP pour n8n (exemple Gmail)
1. Activer la validation en deux étapes sur le compte Google.
2. Compte Google → Sécurité → **Mots de passe d'application** → en créer un « n8n ».
3. Dans n8n : **Credentials → New → SMTP**, nom **SMTP MHS**.
   - Hôte `smtp.gmail.com`, port `465`, SSL activé.
   - Utilisateur : l'adresse Gmail ; mot de passe : le mot de passe d'application.
4. Associer ce credential au nœud « Envoyer l'e-mail de synthèse » et mettre la même adresse dans « fromEmail ».
5. Droits : envoi uniquement. Révoquer le mot de passe d'application après le test.

### Clés Gemini / OpenAI (seulement si utilisées)
1. Créer la clé dans la console du fournisseur, avec les droits minimaux.
2. La placer dans `.env` ou dans une variable d'environnement, jamais dans `settings.py`.
3. En cas de fuite : révoquer la clé et en générer une nouvelle.

## 4. Contrôle avant chaque dépôt Git
```powershell
git status
Select-String -Path *.py -Pattern "api_key","password","secret","token" | Select-Object Filename, Line
```
Aucun secret ne doit apparaître en clair.
