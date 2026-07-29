---
name: hunt
description: >-
  Orchestre une campagne de recherche d'emploi complète avec Auto Emploi : scraping des
  offres, pré-filtre, scoring LLM, shortlist, génération de CV ciblés et préparation des
  candidatures. À utiliser quand l'utilisateur dit « lance une recherche », « trouve-moi
  des offres », « fais tourner le pipeline », « cherche des jobs », « run the hunt »,
  « lance une campagne ».
---

# Hunt — campagne de recherche d'emploi de bout en bout

Ce skill enchaîne tout le pipeline d'Auto Emploi. Il est une **fine couche
d'orchestration** au-dessus de l'existant (`main.py`, `matcher`, `cvgen`, dashboard) :
il n'invente rien, il coordonne.

## Prérequis
- `.env` configuré et `cvgen/profile_master.yaml` rempli. Sinon, rediriger vers les
  skills **`setup`** et **`profil`**.

## Règle d'or : commencer petit
Toujours démarrer par **une seule zone** et un **`--limit` faible** pour valider la
config et la qualité du tri avant un run large. Ne pas gaspiller les quotas gratuits.

## Procédure

### 1. Cadrer la campagne
Confirmer avec l'utilisateur : zones (celles déclarées dans `SEARCH_LOCATIONS`, aujourd'hui
France / Canada / Europe (remote) / Royaume-Uni / Suisse), mots-clés, types
de contrat, et le **seuil de score** retenu (ex. ≥ 60). Réglable via le dashboard
(section Configuration) ou `config.py`.

### 2. Scraper
`poetry run python main.py --phase scrape --zones france --limit 50`
(ou page **Exécution** du dashboard). Surveiller le quota **Apify** — si un compte est
épuisé, le signaler ; ne basculer sur un second compte que si l'utilisateur l'autorise.

### 3. Filtrer
`--phase filter` : applique les exclusions par titre et le pré-filtre déterministe
(contrat, expérience, géo) — écarte le hors-cible **sans coût LLM**.

### 4. Scorer
`--phase process --limit N`. Le routeur LLM tourne sur les providers gratuits (Groq →
NVIDIA → Gemini → OpenRouter). Surveiller la consommation (pages **Overview** / **Quotas**).
Si les modèles gratuits saturent ou notent de façon incohérente, **le dire** : le scoring
peut être repris/complété, il ne faut pas présenter un tri douteux comme fiable.

### 5. Établir la shortlist
Requête **lecture seule** sur `data/jobs_global.json` : présenter les offres retenues
(score ≥ seuil), triées par score global, regroupées par catégorie et par zone.

### 6. Générer les CV ciblés
Pour les meilleures offres : `cvgen.generate_cv_for_job(job, outdir)` (ou bouton
**Générer** du dashboard). **Vérifier chaque PDF** : 1 page et vrai contenu (pas la page
d'erreur Edge). Regénérer si une sortie est incorrecte.

### 7. Préparer les candidatures
Ouvrir les liens des offres retenues et préparer la candidature avec le bon CV.

**Limites strictes (gestes humains) :** l'envoi final, la connexion, la **création de
compte**, la saisie de **mot de passe** et les **CAPTCHA** ne sont PAS automatisés.
L'agent prépare tout ; l'utilisateur effectue le geste irréversible. En cas de détection
de robot, passer à l'offre suivante. Marquer ensuite chaque offre **postulée** ou
**fermée** dans le dashboard.

### 8. Suivre
Les candidatures marquées vivent dans l'onglet **Candidatures** (journal daté, preuve).

## À ne pas faire
- Lancer un run massif sans avoir validé sur un petit échantillon.
- Créer un compte, saisir un mot de passe, résoudre un CAPTCHA, ou envoyer une
  candidature sans validation explicite de l'utilisateur.
- Gonfler les scores ou masquer une incohérence de tri.
- Épuiser volontairement les quotas ; laisser la rotation LLM faire son travail.
