---
name: profil
description: >-
  Construit ou met à jour le profil maître (cvgen/profile_master.yaml), la source de
  vérité qui alimente la génération de CV ciblés d'Auto Emploi, à partir du CV de
  l'utilisateur (fichier PDF/TXT ou texte collé). À utiliser quand l'utilisateur veut
  initialiser son profil, importer/soumettre son CV, remplir profile_master, ou dit
  des choses comme « remplis mon profil », « importe mon CV », « configure mon CV »,
  « setup my profile », « fill profile_master ».
---

# Profil — importer un CV dans `profile_master.yaml`

Ce skill transforme un CV en **profil maître structuré** (`cvgen/profile_master.yaml`),
la source unique de vérité qui alimente la génération de CV ciblés. Le générateur ne
rédige jamais à la volée : il **sélectionne** des éléments taggés dans ce fichier. La
qualité du profil conditionne donc tous les CV produits ensuite.

## Règles d'or (non négociables)

- **Ne jamais inventer.** Toute information absente du CV reste **vide** (`""` ou liste
  vide). Aucune donnée ne doit être supposée, arrondie ou embellie.
- **Tout chiffre vient du CV** et doit être défendable en entretien.
- **Chaque texte existe en FR et EN.** Si le CV est monolingue, traduire fidèlement
  l'autre langue, sans ajouter de contenu.
- **Respecter exactement le schéma** de `cvgen/profile_master.example.yaml`.
- **Validation humaine obligatoire** avant d'écrire le fichier.
- Ne jamais surévaluer l'autorisation de travail ni la prétention salariale.

## Procédure

### 1. Récupérer le CV
Demander à l'utilisateur **soit** le chemin d'un fichier, **soit** de coller le texte.
- PDF : lisible directement avec l'outil **Read**, ou via
  `python .claude/skills/profil/scripts/cv_to_text.py <chemin>`.
- TXT / texte collé : utiliser tel quel.
- .docx / autres : demander un PDF ou le texte collé.

### 2. Compléter les faits administratifs (rarement sur un CV)
Poser explicitement les questions manquantes, car ces champs conditionnent l'auto-
remplissage des formulaires de candidature :
autorisation de travail, prétention salariale (fourchette brute annuelle), mode de
travail, mobilité, date de disponibilité, permis de conduire.

### 3. Charger le schéma
Lire `cvgen/profile_master.example.yaml` pour connaître la structure **exacte** :
clés, sous-clés, listes, et emplacement des `tags`.

### 4. Extraire et mapper vers le schéma
Remplir chaque section à partir du CV :

- `identity` : nom, email, téléphone(s), adresse(s), linkedin, github, (youtube si présent).
- `profile_base.fr` / `.en` : 2-3 phrases factuelles de présentation (diplôme, spécialités, expérience clé).
- `profile_variants` (optionnel) : 1 à 4 variantes d'accroche selon les axes du profil
  (ex. `grc`, `technique`, `ia`), chacune avec ses `tags`. En cas de doute, n'en générer
  qu'une seule ou s'en tenir au profil de base.
- `availability`, `administrative` : d'après les réponses de l'étape 2.
- `experiences[]` : pour **chaque** expérience —
  `id` (slug court), `include` (`always` / `scored` / `never`),
  `start` (`AAAA-MM`, sert au tri antichronologique),
  `org` / `role` / `location` / `dates` (chacun en `{fr, en}`),
  `tags` (liste), et `bullets[]`.
  Chaque bullet : `id`, `tags`, `fr`, `en` — une réalisation reformulée en phrase
  orientée résultat, en conservant les chiffres réels du CV.
- `projects[]` : `id`, `name`, `desc` (`{fr, en}`), `tech`, `tags`, `bullets[]` (`{fr, en}`).
- `education[]` : `degree` (`{fr, en}`), `school`, `location`, `dates`, `optional` si secondaire.
- `certifications` : chaîne unique (séparateur « • »).
- `skills[]` : groupes taggés — `id`, `label` (`{fr, en}`), `tags`, `content` (`{fr, en}`).
- `soft_skills[]` : `id`, `tags`, `fr`, `en`.
- `languages` (`{fr, en}`), `interests` (`{fr, en}`, laisser `en: ""` si non pertinent).

**Champ inconnu → vide.** Ne jamais combler un trou par déduction.

### 5. Présenter pour validation
Restituer le profil **section par section**. Signaler explicitement :
- les champs laissés **vides** (à compléter par l'utilisateur),
- les textes **traduits** automatiquement (à relire),
- les `tags` proposés.
Recueillir les corrections avant toute écriture.

### 6. Écrire après accord
- Si `cvgen/profile_master.yaml` existe, le copier d'abord en `cvgen/profile_master.yaml.bak`.
- Écrire le nouveau fichier.
- Valider le YAML :
  `python -c "import yaml; yaml.safe_load(open('cvgen/profile_master.yaml', encoding='utf-8'))"`.

### 7. Vérifier (recommandé)
Générer un CV de test pour confirmer que le profil est exploitable (bouton *Générer*
du dashboard, ou la fonction `cvgen.generate_cv_for_job`).

## Vocabulaire de tags (réutiliser en priorité)

Les `tags` relient chaque élément aux mots-clés des offres (mécanisme de sélection).
Réutiliser ce vocabulaire, et n'en ajouter que de façon cohérente :

`grc`, `ai-governance`, `ai-security`, `ai-agents`, `ai-tools`, `llm`, `transformers`,
`research`, `quantum`, `hpc`, `security-ops`, `infra`, `banking`, `consulting`,
`python`, `api`, `automation`, `scripting`, `web`, `e-commerce`, `mobile`, `embedded`,
`payments`, `data`, `testing`, `video`, `content`, `client`, `communication`, `service`, `soft`.

Placer les tags pertinents **à la fois** au niveau de l'expérience et de chaque bullet :
un tag au niveau bullet permet de sélectionner finement les réalisations selon l'offre.

## À ne pas faire

- Écrire le fichier sans validation de l'utilisateur.
- Laisser un bullet EN contenir du texte FR (ou l'inverse).
- Inventer des dates, chiffres, technologies ou responsabilités absents du CV.
- Surévaluer le droit au travail ou la rémunération.
