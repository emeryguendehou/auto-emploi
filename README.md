# Auto Emploi

Auto Emploi vous aide à décider **à quelles offres postuler et pourquoi**. À partir de votre CV et de vos critères, les deux skills Codex recherchent des annonces, vérifient les conditions auprès de l’employeur et préparent un bilan avec les liens de candidature. Le registre garde la trace des offres déjà proposées. Par défaut, vous relisez le dossier et décidez de l’envoi.

## Lancer votre première recherche dans Codex

1. **Récupérez le projet.** Sur GitHub, choisissez **Code → Download ZIP**, décompressez l’archive et ouvrez le dossier qui contient ce README dans Codex. Vous pouvez aussi le cloner avec Git. Il vous faut Python 3.11 ou 3.12 pour le registre et un accès aux sites d’emploi depuis Codex.
2. **Préparez votre profil.** Dans un chat du projet, copiez cette demande, puis fournissez votre CV et vos critères lorsque Codex vous les demande :

   > Aide-moi à configurer Auto Emploi pour ma première recherche. Utilise mon CV pour remplir le profil local et demande-moi mes critères manquants. Initialise le registre s’il est absent et conserve mes fichiers existants.

3. **Lancez le skill correspondant au contrat.** Copiez une ligne dans ce chat et remplacez le métier, le lieu et les conditions par les vôtres.

| Vous cherchez… | Exemple à copier dans Codex |
| --- | --- |
| Un CDI en audit IT | `$recherche-cdi Cherche un CDI junior en audit des systèmes d’information à Paris. Privilégie les offres qui acceptent un stage comme première expérience.` |
| Un CDI en logistique | `$recherche-cdi Cherche des CDI en gestion de stocks à Lille. Vérifie les horaires de prise de poste.` |
| Un CDI en communication | `$recherche-cdi Cherche un CDI en communication éditoriale à Nantes. Indique les exemples de rédaction demandés.` |
| Une alternance data et IA | `$recherche-alternance Cherche une alternance data de douze mois à Lyon à partir de septembre. Relève le rythme école/entreprise.` |

**Exemple de résultat fictif.** « Coordinateur logistique, CDI à Lille. Votre stage en entrepôt correspond aux missions d’inventaire. L’annonce indique une prise de poste à 6 h et votre premier bus arrive à 6 h 15. Horaire à confirmer avant de postuler. » Dans un bilan réel, la ligne se termine par le lien employeur. Vous retrouvez le rapport dans `outputs/`.

## Que voulez-vous faire ensuite ?

| Objectif | Où commencer |
| --- | --- |
| Comprendre les deux skills et les fichiers à personnaliser | [Mode d’emploi des skills Codex](.agents/skills/README.md) |
| Essayer le registre avec quatre offres fictives, hors ligne et sans clé API | [Démonstration en deux minutes](docs/automatisations.md#essayer-le-registre-en-deux-minutes) |
| Recevoir un bilan chaque matin | [Programmer les recherches](automations/README.md) |
| Collecter et classer des offres dans une interface web | [Installer le tableau de bord](dashboard/README.md) |
| Produire un CV ciblé à partir d’une offre | [Générer un premier CV](cvgen/README.md) |

Les skills utilisent les métiers inscrits dans votre profil. Le tableau de bord dispose de sa propre grille de notation, initialement orientée cybersécurité et IA. Un exemple explique comment l’adapter à la logistique ou à la communication. [Adapter la grille métier](docs/automatisations.md#adapter-aussi-le-scoring-du-dashboard)

Votre CV, vos critères, les clés API et l’historique des candidatures sont exclus de Git. Quand vous utilisez un service d’IA, il reçoit les données nécessaires à la tâche demandée.

## Contributeurs

- **Emery Guendehou** — auteur et mainteneur

<!-- CONTRIBUTEUR -->

Distribué sous la licence [MIT + NO CLAUDE (MITNC-1.0)](LICENSE).
