# Auto Emploi

Auto Emploi aide à chercher un emploi, à adapter son CV à l’offre et à suivre ses candidatures. Le tableau de bord collecte et classe les annonces. Deux routines Codex peuvent aussi préparer un bilan récurrent, l’une pour les CDI, l’autre pour les alternances.

**Pour essayer en deux minutes**, suivez [le guide des automatisations](docs/automatisations.md). Avec Python seul, vous pouvez proposer quatre offres fictives, relancer la vérification et constater que le registre les reconnaît.

Dans Codex, ouvrez le projet et appelez `$recherche-cdi` ou `$recherche-alternance`. Le guide fournit des [exemples à copier dans un chat](docs/automatisations.md#appeler-les-skills-dans-codex) et les consignes pour planifier les recherches.

| Exemple | Ce que la recherche vérifie |
| --- | --- |
| CDI en audit IT à Paris | Les missions de revue des habilitations correspondent-elles au stage du candidat ? |
| CDI en logistique à Lille | Une prise de poste à 6 h est-elle compatible avec son trajet ? |
| CDI en communication à Nantes | Le candidat dispose-t-il des deux réalisations éditoriales demandées ? |
| Alternance data et IA à Lyon | La durée et le rythme conviennent-ils à sa formation ? |

Les critères personnels pilotent les routines Codex. La grille de scoring du dashboard est initialement réglée pour la cybersécurité et l’IA. Le guide contient une grille de remplacement et les réglages pour chercher dans d’autres domaines.

---

## Pourquoi ce projet

Le marché de l'emploi est saturé et, à la sortie d'école, décrocher un premier CDI relève du
parcours du combattant : il faut répéter les mêmes gestes des centaines de fois — taper des
mots-clés, ouvrir des dizaines d'annonces, juger si elles collent, réadapter son CV pour chacune,
postuler, puis suivre. C'est long, répétitif et décourageant.

Auto Emploi est né de ce constat : puisque le geste est répétitif, autant en faire **une solution
unique, réutilisable par tout le monde**. La machine ramène et trie le volume ; l'humain garde la
décision finale. Le projet est volontairement **piloté par la configuration** : on l'oriente vers
n'importe quel métier, contrat ou pays sans toucher au code.

---

## Ce que fait Auto Emploi

- **Collecte multi-sources** : LinkedIn et Indeed (via Apify), sur plusieurs zones (France, Canada, Europe, Royaume-Uni, Suisse).
- **Pré-filtre déterministe** : écarte le hors-cible (contrat, expérience trop élevée, géo incompatible) **sans coût LLM**.
- **Carences entreprises** : met une entreprise de côté 1 à 12 mois après une candidature, puis la réintègre automatiquement à l'échéance.
- **Scoring par LLM** : chaque offre reçoit une note de fit (0-100), une catégorie, un résumé et quatre notes annexes (rémunération, entreprise, flexibilité, évolution), agrégées en un **score global** pondéré.
- **Génération de CV ciblés** : un CV PDF d'une page, adapté à l'annonce, à partir d'une source de vérité unique — sans rien inventer.
- **Tableau de bord web** : configuration, exécution en direct, suivi des candidatures, thème clair/sombre.
- **Export** CSV (Excel) et synchronisation Notion (optionnelle).

---

## Aperçu

Tableau de bord web (thème clair ci-dessous ; un thème sombre est également disponible).

**Vue d'ensemble** — état du pipeline et consommation des quotas LLM du jour
![Vue d'ensemble](docs/screenshots/overview.jpg)

**Offres** — offres scorées et classées, filtrables, avec génération de CV et suivi des candidatures
![Offres](docs/screenshots/offers.jpg)

**Mon CV** — la source de vérité des CV, en champs structurés (capture avec des données d'exemple)
![Mon CV](docs/screenshots/moncv.jpg)

**Exécution** — lancer les phases du pipeline et suivre la sortie en direct
![Exécution](docs/screenshots/run.jpg)

**Documentation intégrée** — chaque écran expliqué, avec exemples
![Documentation](docs/screenshots/documentation.jpg)

**Configuration** — ex. la page Mots-clés
![Mots-clés](docs/screenshots/keywords.jpg)

---

## Le pipeline

```
Sources (LinkedIn / Indeed)
        │  scraper.py — collecte + normalisation
        ▼
Pré-filtre (prefilter.py)  ──►  écarte le hors-cible, sans LLM
        │
Carences (company_exclusions.py)  ──►  met de côté les entreprises en période
        │                               de carence, réversible à l'échéance
        ▼
Scoring (matcher.py)  ──►  note de fit + 4 axes → score global sur 100
        │                  Gemini direct ou passerelle OmniRoute
        ▼
Base locale (data/jobs_global.json)  ──►  dédup par identité
        ▼
Dashboard  ·  Export CSV  ·  Notion  ·  Génération de CV (cvgen/)
```

Deux « cerveaux » indépendants : **`matcher.py`** (le scoring) et le module **`cvgen/`** (le CV,
assemblage déterministe à partir de `profile_master.yaml`).

---

## Services utilisés

La démonstration du registre fonctionne hors ligne. La collecte LinkedIn et Indeed du dashboard utilise Apify. En mode direct, le scoring utilise Gemini. La passerelle locale facultative OmniRoute peut orienter le scoring, les lettres et l’analyse de CV vers plusieurs modèles. Les coûts et quotas dépendent de vos comptes. [Configurer OmniRoute](docs/omniroute.md)

## Installation

Pour le tableau de bord, installez **Python 3.12**, **Poetry** et **Node.js 22** avec npm. Pour le rendu PDF, le projet peut utiliser Edge ou Chrome sous Windows, ou WeasyPrint avec ses dépendances système.

```bash
git clone https://github.com/emeryguendehou/auto-emploi.git
cd auto-emploi

# 1. Dépendances Python
poetry install

# 2. Frontend du dashboard (une fois, puis après chaque modif React)
npm --prefix dashboard/frontend ci
npm --prefix dashboard/frontend run build

# 3. Fichiers de configuration (copier les exemples anonymisés)
cp .env.example .env                              # clés API
cp cvgen/profile_master.example.yaml cvgen/profile_master.yaml   # votre CV
cp data/criteres.example.md data/criteres.md      # profil pour le scoring
```

Puis lancer le dashboard :

```bash
poetry run uvicorn dashboard.app:app --port 9090   # http://127.0.0.1:9090
```

---

## Configuration pas à pas (avec exemples anonymisés)

Tout se règle depuis le dashboard, mais voici ce que chaque étape attend.

### 1. Clés API — `.env`

Copiez `.env.example` vers `.env`. Pour essayer uniquement le scoring direct, renseignez `GEMINI_API_KEY_1`. Ajoutez `APIFY_TOKEN_LINKEDIN` pour la collecte LinkedIn ou `APIFY_TOKEN_OTHER` pour Indeed. Pour synchroniser les résultats vers votre espace Notion, renseignez les paramètres Notion. La démonstration sur les quatre offres fictives utilise uniquement le registre local.

### 2. Mon CV — `cvgen/profile_master.yaml`

La source de vérité de vos CV. On y remplit une **bibliothèque** d'expériences taguées ; le
générateur sélectionne les plus pertinentes par offre. Chaque bloc existe **en FR et EN**, avec des
**tags** (mots-thèmes en minuscules : `grc`, `python`, `ai-security`…) qui pilotent la sélection.

```yaml
experiences:
  - id: acme-bank
    include: always            # always | scored | never
    start: "2024-01"
    org:  {fr: "ACME Bank — France", en: "ACME Bank — France"}
    role: {fr: "Analyste sécurité (équipe RSSI)", en: "Security Analyst (CISO team)"}
    tags: [grc, security-ops, banking]
    bullets:
      - id: acme-iso
        tags: [grc, banking]
        fr: "Appliqué ISO 27001 et PCI DSS : politiques, contrôle d'accès, revues périodiques."
        en: "Applied ISO 27001 and PCI DSS: policies, access control, periodic reviews."
```

### 3. Profil candidat — `data/criteres.md`

Un texte libre décrivant qui vous êtes et ce que vous cherchez. Il est **injecté dans le prompt de
scoring** : plus il est précis, plus le tri est juste. (À ne pas confondre avec `profile_master.yaml`,
qui sert au CV, pas au scoring.)

```markdown
## OBJECTIF (par priorité)
1. Cybersécurité GRC : gouvernance, risque, conformité, audit.
2. Sécurité technique : cloud, AppSec, IAM.
3. Développement Python & automatisation.
```

### 4. Mots-clés — page « Mots-clés »

Les termes envoyés aux sites (un par ligne). Exemple cybersécurité :

```
cybersécurité
consultant GRC
analyste SOC
IAM
ingénieur cybersécurité
```

Les champs d'exclusion utilisent des expressions régulières (voir la documentation intégrée).

### 5. Types de contrat — page « Types de contrat »

Cases à cocher : `CDI`, `CDD`, `STAGE`, `ALTERNANCE`. Exemple : cocher **CDI** et **CDD** uniquement.

### 6. Zones de scrape — page « Zones de scrape »

- **France** — tous modes (présentiel, hybride, télétravail). LinkedIn + Indeed.
- **Canada** — télétravail uniquement, réalisable depuis la France. LinkedIn + Indeed.
- **Europe (remote)** — Union européenne, télétravail uniquement. LinkedIn seul.
- **Royaume-Uni** — télétravail uniquement. Hors UE, donc absent de la zone Europe. LinkedIn seul.
- **Suisse** — télétravail uniquement. Hors UE, donc absente de la zone Europe. LinkedIn seul.

Hors France, seul le 100 % télétravail est retenu : la cible est un candidat basé en France. Les
zones se déclarent dans `SEARCH_LOCATIONS` (`config.py`), avec leur `geoId` LinkedIn et la
description affichée dans le dashboard.

### 7. Pré-filtre — page « Pré-filtre »

Écarte avant le LLM. Exemple : **expérience maximale = 3 ans**, et termes regex qui éliminent les
contrats hors CDI/CDD :

```
\bfreelance\b
\bportage\b
mission
```

### 8. Exclusions entreprises — page « Exclusions entreprises »

Met une entreprise de côté le temps de sa **période de carence** — ce délai (souvent 6 mois) pendant
lequel une nouvelle candidature n'a aucune chance d'être examinée après un premier envoi ou un
entretien.

- **Durée** : de 1 à 12 mois, **6 par défaut**. Ré-ajouter une entreprise déjà listée relance sa carence.
- **Correspondance** : insensible à la casse et aux accents, sur des **mots entiers** — « Sopra Steria »
  attrape « Sopra Steria Group », mais « Ida » n'attrape pas « Nvidia ».
- **Effet** : au *scrape* les offres ne sont pas ingérées ; au *process* celles déjà en base sont
  écartées **avant le LLM**, donc sans consommer de quota.
- **Expiration automatique** : à l'échéance, l'entreprise sort seule de la liste et une notification
  l'annonce (pastille dans le menu + bandeau).

Les offres retenues ne sont **pas éliminées** : elles restent non scorées et repassent au scoring dès
l'expiration. C'est la différence avec le pré-filtre et les exclusions par titre, qui éliminent
définitivement à 0.

L'état vit dans `data/company_exclusions.json` (gitignoré, personnel).

### 9. Prompts & Quotas — pages dédiées

**Prompts** : la grille de notation du LLM (à ajuster pour durcir/assouplir le tri). **Quotas LLM** :
les limites journalières et la cadence de chaque fournisseur.

---

## Utilisation

### Dashboard (recommandé)

`http://127.0.0.1:9090` — pages **Vue d'ensemble**, **Offres**, **Candidatures**, **Offres fermées**,
**Exécution** (lancer les phases avec logs en direct), **Assistant** (à venir), et toute la
**Configuration** (Mots-clés, Types de contrat, Zones, Pré-filtre, Exclusions entreprises, Prompts,
Profil candidat, Mon CV, Quotas). Une page **Documentation** intégrée explique chaque écran ; un
sélecteur de thème clair/sombre est en haut à droite.

### CLI

```bash
poetry run python main.py --phase all                    # cycle complet
poetry run python main.py --phase scrape                 # collecte
poetry run python main.py --phase process --limit 30     # scoring par lots de 30
poetry run python main.py --phase generate               # CV ciblés
poetry run python export_csv.py --min 60                 # export CSV des retenues
```

Le scoring **avance** : une offre déjà jugée (retenue ou rejetée) ne repasse jamais ; seuls les
échecs transitoires (quota/réseau) sont réessayés. La dédup se fait sur `titre|entreprise|localisation`.

### Assistant — skills Claude Code

Le dépôt embarque trois **skills** dans `.claude/skills/`. Ce sont des procédures écrites que
[Claude Code](https://claude.com/claude-code) charge automatiquement quand la demande correspond : au
lieu de retenir les commandes et l'ordre des étapes, on décrit l'intention en français et l'assistant
suit le mode d'emploi du projet.

| Skill | À quoi il sert | Se déclenche sur |
|---|---|---|
| **`setup`** | Amener un clone vierge à un Auto Emploi fonctionnel : dépendances, `.env` selon les services utilisés, profil maître, config, lancement du dashboard. | « configure le projet », « par où je commence », « first run » |
| **`profil`** | Transformer un CV (PDF ou texte collé) en `cvgen/profile_master.yaml` structuré et taggé — la source de vérité qui alimente tous les CV générés. | « importe mon CV », « remplis mon profil » |
| **`hunt`** | Orchestrer une campagne complète : scrape → filtre → scoring → shortlist → CV ciblés → préparation des candidatures, avec surveillance des quotas. | « lance une recherche », « trouve-moi des offres » |

Ils encodent surtout les **garde-fous** du projet, qu'un assistant générique ignorerait :

- commencer par **une zone et un `--limit` faible** avant tout run large, pour ne pas brûler les
  quotas gratuits ;
- **ne jamais inventer** une ligne de CV — un champ absent du CV source reste vide ;
- ne **jamais saisir** une clé API, un mot de passe, créer un compte ni résoudre un CAPTCHA à la place
  de l'utilisateur ; l'assistant prépare, l'humain valide le geste irréversible ;
- signaler un tri douteux plutôt que de le présenter comme fiable.

Les skills sont **optionnels** : le projet s'utilise intégralement par le dashboard et la CLI. Ils ne
sont lus que si vous ouvrez le dépôt avec Claude Code.

---

## Génération de CV

Le CV n'est pas rédigé par une IA à chaque fois : il est **assemblé de façon déterministe** à partir
de `cvgen/profile_master.yaml`. Le système lit l'offre, en déduit les thèmes importants (via les
**tags**), sélectionne les bullets pertinents, applique les **règles pays** (format FR / Québec /
international) et rend un **PDF d'une page** via un navigateur headless. Avantage : **zéro
hallucination** — chaque ligne du CV existe déjà dans votre profil.

---

## Stack technique

Python (Poetry) · FastAPI + SSE · React + TypeScript (Vite) · Apify · litellm (Groq / Gemini /
NVIDIA / OpenRouter) · Notion API · rendu PDF via navigateur headless.

---

## Structure du projet

```
auto-emploi/
├── config.py            # Configuration centrale
├── main.py              # Orchestrateur CLI (phases)
├── scraper.py           # Scraping multi-sources + normalisation
├── prefilter.py         # Pré-filtre déterministe (avant LLM)
├── company_exclusions.py # Carences entreprises (exclusion temporaire)
├── matcher.py           # Scoring LLM + rotation des fournisseurs
├── data_loader.py       # Base JSON locale, statuts, dédup
├── generator.py         # Lettre de motivation (délègue le CV à cvgen/)
├── notion_db.py         # Synchronisation Notion (optionnelle)
├── utils.py             # Logging, env, helpers
├── export_csv.py        # Export CSV (Excel)
│
├── cvgen/               # Génération de CV ciblés (déterministe)
│   ├── profile_master.example.yaml   # exemple anonymisé (à copier)
│   ├── generate_cv.py · offer_mapping.py · pdf_engine.py · ...
│
├── dashboard/
│   ├── app.py           # API FastAPI + SSE
│   └── frontend/        # SPA React + TypeScript (Vite)
│
├── data/
│   └── criteres.example.md           # exemple anonymisé (à copier)
│
├── .claude/skills/      # Skills Claude Code (setup · profil · hunt)
│
├── .env.example         # modèle de clés API
└── pyproject.toml
```

Les fichiers de données personnelles (`profile_master.yaml`, `criteres.md`, `data/*.json`, `.env`)
sont **exclus du dépôt** ; seuls leurs équivalents `*.example.*` sont versionnés.

---

## Contributeurs

- **Emery Guendehou** — auteur et mainteneur
<!-- CONTRIBUTEUR -->

---

## Licence

Distribué sous licence **MIT** — voir [`LICENSE`](LICENSE).
