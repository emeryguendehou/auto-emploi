# Tableau de bord Auto Emploi

Le tableau de bord sert à collecter des annonces, lire leur note de pertinence, sélectionner celles à traiter et préparer un CV. Dans **Offres**, vous pouvez filtrer les résultats et examiner ce qui a motivé la note. Pour utiliser uniquement les deux skills dans Codex, suivez [le démarrage du projet](../README.md#lancer-votre-première-recherche-dans-codex).

![Tableau des offres avec filtres et scores](../docs/screenshots/offers.jpg)

## Ouvrir le tableau de bord

Installez Python 3.12, Poetry et Node.js 22 avec npm. Dans un terminal, placez-vous à la **racine du projet**, là où se trouve `pyproject.toml`, puis exécutez :

```sh
poetry install
npm --prefix dashboard/frontend ci
npm --prefix dashboard/frontend run build
poetry run uvicorn dashboard.app:app --host 127.0.0.1 --port 9090
```

Ouvrez [le tableau de bord local](http://127.0.0.1:9090). Sur une copie neuve, la liste des offres est vide. Le menu **Documentation** décrit les écrans. Laissez le terminal ouvert pendant l’utilisation.

## Faire une première collecte

1. À la racine, copiez `.env.example` vers `.env` si ce dernier est absent. Pour LinkedIn, renseignez `APIFY_TOKEN_LINKEDIN`. Pour Indeed, renseignez `APIFY_TOKEN_OTHER`. En mode direct, la notation utilise `GEMINI_API_KEY_1`. Relancez le serveur après avoir modifié les clés. Les coûts et quotas dépendent de vos comptes.
2. Préparez votre [profil et vos critères](../.agents/skills/README.md). Dans **Mots-clés**, commencez par une requête, par exemple « auditeur SI junior ». Dans **Types de contrat**, choisissez CDI et dans **Zones de scrape**, activez France. Les sources et zones disponibles incluent aussi le Canada, l’Union européenne, le Royaume-Uni et la Suisse selon la configuration.
3. Depuis **Exécution**, lancez la collecte. Vous pouvez ensuite limiter le premier lot à cinq offres en lançant `poetry run python main.py --phase process --limit 5` dans un second terminal, à la racine. Dans **Offres**, ouvrez une fiche et comparez les raisons du score à vos critères.

Pour un autre domaine, adaptez aussi les filtres d’exclusion et la grille du tableau de bord. [Exemple de configuration en logistique](../docs/automatisations.md#adapter-aussi-le-scoring-du-dashboard)

## Réglages et sorties

| Besoin | Où agir |
| --- | --- |
| Régler le niveau d’expérience ou écarter des intitulés hors cible | **Pré-filtre** et **Mots-clés** |
| Suspendre temporairement la collecte pour une entreprise | **Exclusions entreprises** permet de choisir une durée de 1 à 12 mois |
| Modifier les instructions de notation ou consulter la consommation | **Prompts** et **Quotas LLM**. Le mode direct utilise Gemini. Pour un autre routage, voir [OmniRoute](../docs/omniroute.md). |
| Préparer un CV à partir d’une annonce | Renseignez **Mon CV**, puis utilisez **Générer** dans **Offres**. [Guide du CV](../cvgen/README.md) |
| Exporter les offres ayant obtenu au moins 60 | Depuis la racine, exécutez `poetry run python export_csv.py --min 60` |
| Synchroniser les offres retenues dans Notion | Renseignez les variables Notion dans `.env`, puis utilisez la phase `notion` du programme `main.py` |

Les offres et leur suivi sont conservés dans `data/jobs_global.json`. Espacez les opérations qui écrivent dans ce registre commun. Les utilisateurs de Claude Code disposent également des procédures [setup, profil et hunt](../.claude/skills/).
