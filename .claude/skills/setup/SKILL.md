---
name: setup
description: >-
  Onboarding et configuration initiale d'Auto Emploi sur un clone vierge : dépendances,
  fichier .env (clés API des providers, tous gratuits), profil maître, config
  (mots-clés / zones / quotas) et lancement du dashboard. À utiliser quand l'utilisateur
  vient d'installer le projet, ou dit « configure le projet », « installe / setup Auto
  Emploi », « par où je commence », « aide-moi à démarrer », « first run », « getting started ».
---

# Setup — configuration initiale d'Auto Emploi

Ce skill amène un clone vierge à un Auto Emploi **fonctionnel**. Le projet est conçu
pour tourner **entièrement sur des tiers gratuits** : la stratégie est de brancher
plusieurs clés API, car chaque clé apporte son propre quota gratuit et le routeur LLM
bascule automatiquement de l'une à l'autre.

## Règles de sécurité (non négociables)

- **Ne jamais saisir soi-même une clé/token secret.** Guider l'utilisateur pour qu'il
  colle **lui-même** ses clés dans `.env`. L'agent ne manipule que la **présence** des
  variables, jamais leur valeur.
- **Ne jamais afficher, logger ou committer** le contenu de `.env` (déjà gitignoré).
- Si une clé a fuité, indiquer à l'utilisateur de la **révoquer** immédiatement.

## Procédure

### 1. Prérequis
Vérifier (et guider l'installation si absent) :
- **Python 3.12+** (`python --version`)
- **Poetry** (`poetry --version`)
- **Node.js 18+** (`node --version`), pour compiler le dashboard.

### 2. Dépendances
`poetry install`

### 3. Fichier `.env` — clés API (tout gratuit)
Copier le modèle : `cp .env.example .env`. Puis accompagner l'utilisateur, provider par
provider. **Remplir seulement ce qu'on a** : tout slot vide est ignoré automatiquement.

| Provider | Variables | Rôle | Où l'obtenir |
|---|---|---|---|
| **Apify** (requis pour scraper) | `APIFY_TOKEN_LINKEDIN`, `APIFY_TOKEN_OTHER` (peut être identique) | Scraping LinkedIn + Indeed | console.apify.com → Settings → API tokens |
| **Groq** (scoring principal) | `GROQ_API_KEY_1`, `GROQ_API_KEY_2` | LLM rapide gratuit ; 2 comptes = quota doublé | console.groq.com/keys |
| **Gemini** (fallback, jusqu'à 7 clés) | `GEMINI_API_KEY_1` … `_7` | Chaque clé ajoute du quota gratuit | aistudio.google.com/apikey |
| **OpenRouter** (recommandé) | `OPENROUTER_API_KEY` | Génération CV (DeepSeek R1 free) + fallback scoring | openrouter.ai/keys |
| **NVIDIA NIM / Cerebras / Mistral** (optionnels) | `NVIDIA_NIM_API_KEY`, `CEREBRAS_API_KEY`, `MISTRAL_API_KEY` | Élargir la rotation | voir commentaires du `.env.example` |
| **Notion** (optionnel) | `NOTION_API_KEY`, `NOTION_DB_ID`, `NOTION_PARENT_PAGE_ID` | Miroir des offres | notion.so/my-integrations |

Pour Notion : après avoir renseigné `NOTION_API_KEY` et `NOTION_PARENT_PAGE_ID`, lancer
`poetry run python setup_notion.py` (crée la base et affiche le `NOTION_DB_ID` à coller).

Les **quotas journaliers configurés** de chaque provider sont visibles et modifiables
dans le dashboard, page **Quotas LLM**.

### 4. Profil maître
Le fichier `cvgen/profile_master.yaml` (gitignoré) alimente la génération de CV.
Deux options :
- **Recommandé** : invoquer le skill **`profil`** (importer un CV → remplissage guidé).
- **Manuel** : `cp cvgen/profile_master.example.yaml cvgen/profile_master.yaml` puis remplir.

### 5. Configuration (non secrète)
Régler la cible via le dashboard (section **Configuration**) ou `config.py` :
mots-clés, zones de scrape, types de contrat, pré-filtre, quotas. Un profil bien rempli
et des mots-clés précis conditionnent la qualité du tri.

### 6. Dashboard
```
cd dashboard/frontend && npm install && npm run build && cd ../..
poetry run uvicorn dashboard.app:app --port 9090
```
Ouvrir http://localhost:9090. La page **Documentation** décrit chaque écran.

### 7. Validation
- Vérifier la **présence** des clés sans afficher les valeurs, p. ex. :
  `python -c "import os; from dotenv import load_dotenv; load_dotenv(); print({k: bool(os.getenv(k)) for k in ['APIFY_TOKEN_LINKEDIN','GROQ_API_KEY_1','GEMINI_API_KEY_1','OPENROUTER_API_KEY']})"`
- Premier run de bout en bout depuis la page **Exécution** (ou en CLI :
  `poetry run python main.py --phase scrape` puis `--phase process`), en commençant
  par une **zone unique** et un **`--limit`** faible pour ne pas épuiser les quotas.

## À ne pas faire
- Saisir ou afficher une clé secrète à la place de l'utilisateur.
- Committer `.env` ou `cvgen/profile_master.yaml`.
- Lancer un scrape/scoring massif avant d'avoir validé la config sur un petit échantillon.
