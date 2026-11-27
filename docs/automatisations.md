# Reproduire les deux recherches dans Codex

La routine CDI passe d’un métier à l’autre à partir des critères de la personne. La routine alternance ajoute quatre vérifications qui changent la décision de postuler : formation, durée, rythme et date de début. Elles partagent un registre pour reconnaître une annonce déjà vue sur un autre site.

## Essayer le registre en deux minutes

Depuis la racine du dépôt, avec Python 3.11 ou 3.12, lancez les commandes suivantes. Elles utilisent quatre offres fictives et une base de démonstration distincte de votre suivi. Aucun compte ni clé API n’est nécessaire.

```sh
python candidature_registry.py init --db tmp/demo/jobs.json
python candidature_registry.py check --db tmp/demo/jobs.json --input examples/offres.json
python candidature_registry.py propose --db tmp/demo/jobs.json --input examples/offres.json
python candidature_registry.py check --db tmp/demo/jobs.json --input examples/offres.json
```

Au premier contrôle, les quatre résultats indiquent `"can_propose_as_new": true`. Après la proposition, chacun indique `already_proposed` et `"can_propose_as_new": false`. L’initialisation refuse d’écraser un registre existant. Pour refaire l’exercice depuis zéro, choisissez un nouveau chemin dans les quatre commandes.

## Quatre exemples de décisions

Les métiers, employeurs, profils et annonces ci-dessous sont fictifs. Chaque ligne illustre une recherche pour une personne dont le profil convient à ce domaine. Les quatre fiches complètes sont dans [le jeu d’offres](../examples/offres.json).

| Offre et lieu | Requête possible | Élément du CV à rechercher | Décision illustrée dans le bilan |
| --- | --- | --- | --- |
| CDI · Auditeur IT junior · Paris | auditeur SI junior, contrôle interne IT | Stage avec revue des habilitations et collecte de preuves | À proposer. Le cabinet accepte un stage et les missions reprennent les contrôles déjà pratiqués. |
| CDI · Coordinateur logistique junior · Lille | coordinateur logistique, gestionnaire de stocks | Stage en entrepôt avec inventaires et utilisation d’un WMS | À clarifier. Les missions correspondent, mais le poste démarre à 6 h sur site. Vérifier le trajet à cette heure. |
| CDI · Communication éditoriale · Nantes | chargé de communication, rédacteur newsletter | Calendrier éditorial et newsletters rédigées en association | À proposer si deux réalisations peuvent être partagées. Le dossier doit inclure ces exemples. |
| Alternance · Data et IA · Lyon | alternance data analyst, apprentissage Python SQL | Projet de nettoyage de données, formation et disponibilité en septembre | Durée compatible avec douze mois. Faire confirmer le rythme école/entreprise avant l’envoi. |

### À quoi ressemble un bilan du matin ?

Extrait fictif pour une recherche logistique à Lille :

> Lundi 9 novembre, une offre à examiner, aucun envoi. Le CDI de Sillage correspond à votre stage en entrepôt. Le premier bus arrive à 6 h 15 et l’annonce prévoit une prise de poste à 6 h. À vérifier avec l’employeur avant de préparer le dossier. La même annonce figure sur deux plateformes sous la référence DEMO-LOG-02. Elle compte une seule fois.

Si le lendemain l’employeur confirme qu’un démarrage à 6 h 30 est possible, le bilan signale ce changement et reprend la même fiche.

## Préparer votre première recherche réelle

1. Ouvrez le clone local dans Codex. Copiez `data/criteres.example.md` vers `data/criteres.md` et `cvgen/profile_master.example.yaml` vers `cvgen/profile_master.yaml` si vos fichiers personnels sont encore absents. Remplacez les données d’exemple par votre parcours.
2. Dans les critères, donnez des conditions observables. Pour une recherche logistique, écrivez par exemple « CDI dans la métropole lilloise, accessible en transport avant 7 h, stage de six mois en entrepôt, inventaires sur WMS, aucun permis cariste ». Pour une alternance, indiquez la formation, la durée et le calendrier possibles.
3. Sur un clone neuf, exécutez `python candidature_registry.py init` une seule fois. Si le pipeline a déjà créé `data/jobs_global.json`, utilisez cette base. Planifiez les écritures des deux routines et du dashboard à des moments distincts.
4. Lancez la consigne CDI ou alternance ci-dessous une première fois dans le projet. Vérifiez dans le bilan les annonces réellement ouvertes, les liens et le motif des exclusions. Les capacités de navigation et les accès aux plateformes doivent être disponibles dans l’environnement qui exécutera la recherche.

## Appeler les skills dans Codex

Ouvrez le dossier `auto-emploi` dans Codex et démarrez un chat dans ce projet. Les deux skills du dépôt se trouvent dans `.agents/skills/`. Une fois votre profil et votre registre prêts, saisissez `$`, choisissez le skill voulu et précisez votre recherche.

| Skill du dépôt | Exemple à copier dans un chat |
| --- | --- |
| [recherche-cdi](../.agents/skills/recherche-cdi/SKILL.md) | `$recherche-cdi Cherche des CDI de coordinateur logistique autour de Lille. Vérifie si je peux arriver à l’heure avec les transports indiqués dans mon profil.` |
| [recherche-alternance](../.agents/skills/recherche-alternance/SKILL.md) | `$recherche-alternance Cherche une alternance data à Lyon pour douze mois à partir de septembre. Indique les annonces dont le rythme école/entreprise reste à confirmer.` |

Les deux skills utilisent votre profil et le même registre local. Pour essayer sur des offres fictives, suivez d’abord l’exercice en début de guide.

## Programmer les deux routines

Dans les automatisations de Codex, créez deux tâches locales récurrentes rattachées au **même clone**. Donnez à chacune sa propre consigne, son horaire et son fuseau. Exemple de programmation du lundi au vendredi en heure de Paris :

| Nom | Horaire d’exemple | Consigne à copier |
| --- | --- | --- |
| Recherche alternance | 03 h 00 | `$recherche-alternance Utilise mon profil local pour vérifier les nouvelles offres d’alternance. Prépare le bilan et les dossiers pour relecture.` |
| Recherche CDI | 04 h 00 | `$recherche-cdi Utilise mon profil local pour vérifier les nouvelles offres de CDI dans mes domaines cibles. Prépare le bilan et les dossiers pour relecture.` |

Choisissez des horaires où la machine et Codex peuvent exécuter les tâches. Si vos recherches durent plus d’une heure, espacez les horaires. Les fichiers du dépôt décrivent le travail à effectuer. La création des deux tâches dans votre installation active leur planification.

Pour autoriser ultérieurement des envois, précisez dans **votre** consigne les employeurs ou critères admissibles, le CV autorisé et les cas à laisser en relecture. Exemple de limite : « Prépare uniquement les dossiers dont le rythme d’alternance est inconnu. » Le bilan compte un envoi quand il existe une confirmation de l’employeur ou de son outil de recrutement.

## Adapter aussi le scoring du dashboard

Les routines Codex ci-dessus lisent directement vos critères. Le pipeline Python livré avec le projet utilise, lui, une grille spécialisée cyber/IA. Pour reproduire l’exemple logistique dans le dashboard :

1. Dans **Mots-clés**, saisissez « coordinateur logistique » et « gestionnaire de stocks ». Cochez CDI dans **Types de contrat** et vérifiez les filtres de titre, d’expérience et de zone. Dans **Profil candidat**, recopiez vos critères de trajet, d’horaires et d’expérience.
2. Dans `config.py`, ajoutez `"Logistique"` à `JOB_CATEGORIES` pour obtenir ce libellé dans les résultats. Pour la communication, utilisez `"Communication éditoriale"`. Ces libellés servent à la classification détaillée.
3. Dans **Prompts**, remplacez le prompt système cyber/IA par [la grille multidomaine](../examples/grille-multidomaine.md). Conservez le prompt de scoring qui demande les champs JSON. Relancez le service après les modifications, puis testez sur quelques offres nouvelles. Les offres déjà évaluées gardent leur score.
4. Pour les CV ciblés, renseignez les expériences de ce métier dans le profil maître. Vérifiez la sélection finale. La table `KEYWORD_TO_TAGS` de `cvgen/generate_cv.py` permet d’ajouter le vocabulaire métier si le tri des expériences le demande.

Les critères, le CV source, les clés, les bilans et les preuves de candidature restent dans les fichiers locaux ignorés par Git. En utilisant le scoring ou la génération de texte par API, le contenu nécessaire à cette tâche est transmis au fournisseur configuré.
