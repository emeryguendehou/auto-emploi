# Générer un CV ciblé

À partir d’une annonce et de votre profil, le générateur sélectionne les expériences, compétences et projets à mettre en avant. Par exemple, pour un poste d’audit IT, il peut faire remonter une revue des habilitations si elle figure dans votre parcours. Il produit un CV en HTML et, lorsqu’un moteur de rendu est disponible, en PDF.

## Essayer avec le profil d’exemple

1. Ouvrez un terminal à la **racine du projet** et exécutez `poetry install` avec Python 3.12. La génération ci-dessous fonctionne sans clé API.
2. Sur une copie neuve, dupliquez [le profil d’exemple](profile_master.example.yaml) dans le même dossier sous le nom `profile_master.yaml`. Si vous avez déjà votre propre profil, gardez-le ou utilisez un clone séparé pour la démonstration.
3. Depuis la racine, exécutez :

   ```sh
   poetry run python -m cvgen.generate_cv --offer cvgen/examples/offer_grc_fr.json --out out/cv-demo
   ```

4. Ouvrez `out/cv-demo/CV_Wavestone_Grc.html`. Avec un moteur PDF disponible, vous trouverez aussi `CV_Wavestone_Grc.pdf` dans ce dossier. Vérifiez les expériences sélectionnées, la langue et le nombre de pages.

Sous Windows, le générateur peut utiliser Edge ou Chrome installé à son emplacement standard. Il peut également utiliser WeasyPrint avec ses dépendances système. Si le terminal indique « PDF non généré », ouvrez le HTML dans votre navigateur et choisissez **Imprimer → Enregistrer au format PDF**.

## Utiliser votre propre offre

Remplacez les données fictives de `cvgen/profile_master.yaml` par vos coordonnées et votre parcours. Pour chaque expérience, renseignez les formulations françaises et anglaises que vous souhaitez pouvoir utiliser et ajoutez des mots-clés métier. Les champs et leur structure figurent dans [le profil d’exemple](profile_master.example.yaml).

Prenez [l’offre d’exemple](examples/offer_grc_fr.json) comme modèle et enregistrez votre annonce sous `data/mon-offre.json`. Renseignez notamment `title`, `company`, `description` et `keywords`. Lancez ensuite :

```sh
poetry run python -m cvgen.generate_cv --offer data/mon-offre.json --country fr --template paris --out out/mes-cv
```

Pour une offre déjà dans le [tableau de bord](../dashboard/README.md), utilisez **Générer** depuis **Offres**. Le projet convertit la fiche dans le format attendu par le générateur.

## Adapter le rendu

- **Pays et langue.** Les valeurs de `--country` sont `fr`, `ca-qc`, `ca-en` et `intl`. Les conventions de chaque marché figurent dans [les règles par pays](country_rules.yaml).
- **Mise en page.** Le modèle classique et les 27 modèles nommés par ville modifient la présentation. Essayez `--template paris` ou `--paper letter`. Le générateur raccourcit le contenu pour viser une page.
- **Pertinence.** Si une expérience importante ne ressort pas, vérifiez ses mots-clés dans le profil et ceux de l’annonce. Pour étendre le vocabulaire à un nouveau métier, la correspondance `KEYWORD_TO_TAGS` se trouve dans [le générateur](generate_cv.py).
