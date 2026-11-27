# Auto-emploi avec OmniRoute

Version installée par le lanceur Windows : **OmniRoute 3.8.50**.

## Utilisation

- Auto-emploi : http://127.0.0.1:9090/quotas
- OmniRoute : http://127.0.0.1:20128/dashboard
- Pour relancer les deux services : `powershell -ExecutionPolicy Bypass -File scripts/start_autoemploi.ps1`.
- Le mot de passe initial du dashboard OmniRoute est conservé localement dans `.runtime/omniroute/server.env`, variable `INITIAL_PASSWORD`. Ne pas publier ce fichier.
- Pour copier ce mot de passe sans l'afficher : `powershell -ExecutionPolicy Bypass -File scripts/copy_omniroute_password.ps1`, puis le coller dans le formulaire de connexion. Cette commande fonctionne aussi depuis l'invite de commandes Windows.
- Ne pas utiliser `npx omniroute reset-password` depuis la racine du projet : sans le `DATA_DIR` de cette installation, cette commande cible un autre dossier de données. Le mot de passe initial reste valable tant qu'il n'a pas été changé dans OmniRoute.
- Les services démarrent en arrière-plan, sur la boucle locale uniquement. Aucun démarrage automatique avec Windows n'a été ajouté.

## Routage actif

| Tâche | Combo | Ordre des modèles |
|---|---|---|
| Scoring JSON | emploi-score | Gemini 2.5 Flash-Lite → GPT-OSS-20B chez Groq |
| Analyse offre/CV | emploi-analyse | GPT-OSS-120B chez Groq → Gemini 2.5 Flash-Lite |
| Lettre | emploi-lettre | GPT-OSS-120B chez Groq → Gemini 2.5 Flash-Lite |
| Accroche optionnelle | emploi-score | Même route, sortie courte ; hook désactivé par défaut |

Le script importe les clés présentes dans votre fichier local. Les routes fournies utilisent Gemini et Groq. Configurez vos comptes et vérifiez leur accès aux modèles choisis.

Le CV reste déterministe. Apify et Notion restent des connexions indépendantes.

Les combos utilisent un ordre explicite, avec un délai cible de 30 secondes, un délai global de 85 secondes et aucun retry supplémentaire configuré au niveau combo. Le client ne retente pas implicitement chez un autre fournisseur hors OmniRoute. Le plafond SDK est 90 secondes ; le mode direct possède également un plafond total de 150 secondes entre ses tentatives.

La clé applicative Auto-emploi limite les connexions à Gemini/Groq, n'enregistre pas les contenus dans les journaux de cette clé côté passerelle, et possède des limites de consommation comptabilisée de 1 USD/jour et 5 USD/semaine. Ces limites sont modifiables dans OmniRoute ; elles ne constituent pas une garantie tarifaire du fournisseur. Les modèles gratuits et leur disponibilité dépendent des comptes.

## Changements métier

- Le prompt suit désormais les contrats de `config.JOB_TYPES` (dont alternance).
- Les expressions trop générales qui rejetaient l'audit interne cyber et le contrôle interne IT ont été retirées. Les exclusions financières spécifiques restent.
- Une réponse JSON incomplète, hors schéma ou tronquée n'est pas sauvegardée comme un rejet. L'offre reste à réessayer.
- Les descriptions sont transmises intégralement au scoring, aux lettres et aux notes.
- Sans salaire chiffré, l'axe rémunération est exclu de la moyenne pondérée ; aucune estimation ne remplace l'information absente.
- Le modèle réellement retourné, la route et les tokens sont conservés dans le résultat du scoring.
- La page Quotas affiche le backend actif. En mode OmniRoute, la modification des anciens quotas Python est désactivée pour éviter des réglages sans effet.
- Le score de pertinence reste issu de l'analyse LLM ; la moyenne multicritère est calculée en Python. Une extraction détaillée de preuves et le calcul intégral du barème sont des améliorations possibles, pas des fonctionnalités revendiquées ici.

## Fichiers et diagnostics

- `llm_client.py` : point d'entrée commun aux quatre tâches, validation, délais, gestion des incidents.
- `scoring_contract.py` : validation des champs, types, bornes et catégories.
- `logs/llm_calls.jsonl` : tâche, route, modèle, succès, latence et tokens. Ni prompts ni clés dans ce journal.
- `logs/llm_state.sqlite3` : compteurs et suspensions partagés entre processus. Les identifiants de slots sont hachés.
- `.runtime/omniroute/` : installation et données locales, ignorées par Git.
- `scripts/configure_omniroute.py` : import idempotent des connexions par nom et configuration des trois combos ; ne bascule pas le backend.
- `scripts/smoke_omniroute.py` : vrais appels sur données fictives pour les trois tâches, sans écriture dans les offres.
- `scripts/verify_scoring.py` : cas fictifs ciblés, résultats dans `.runtime/omniroute/scoring-checks.json`.

Les paramètres de raisonnement passent dans le corps destiné à la passerelle, car LiteLLM ne reconnaît pas les noms des combos comme des modèles de son catalogue. Le scoring dispose de 4 096 tokens : le premier essai à 2 048 tronquait le JSON après consommation du raisonnement.

## Installation sur une nouvelle copie

1. Installer les dépendances Python du projet avec Poetry et celles du frontend.
2. Renseigner le `.env` à partir de `.env.example`.
3. Lancer `scripts/start_omniroute.ps1`, qui installe la version figée et crée des secrets locaux si nécessaire.
4. Attendre la disponibilité de la passerelle, puis exécuter `poetry run python scripts/configure_omniroute.py`.
5. Exécuter les tests réels ; ensuite choisir `LLM_BACKEND=omniroute` dans `.env`.
6. Compiler le frontend avec `npm --prefix dashboard/frontend run build` et démarrer Auto-emploi.

## Retour au mode direct

Mettre `LLM_BACKEND=direct` dans `.env`, puis relancer le dashboard. Le mode direct utilise les clés Gemini et les modèles `LLM_DIRECT_MODEL_*`. Il conserve des compteurs persistants et des suspensions communes aux tâches. Ses limites locales ne savent pas déduire si plusieurs clés appartiennent au même projet Google : les quotas du fournisseur restent la référence.
