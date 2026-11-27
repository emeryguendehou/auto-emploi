# Les deux skills de recherche d’emploi

Un *skill* est une procédure que vous appelez par son nom dans un chat Codex. Ces deux skills comparent les annonces à votre profil et enregistrent celles déjà proposées. Vous obtenez un bilan avec les liens employeurs, les raisons de retenir chaque offre et les points à vérifier.

| Quel contrat cherchez-vous ? | Skill à utiliser |
| --- | --- |
| Un CDI, ou un CDD si vous le demandez | [`$recherche-cdi`](recherche-cdi/SKILL.md) vérifie le contrat, les missions, le niveau et le lieu. |
| Une alternance | [`$recherche-alternance`](recherche-alternance/SKILL.md) vérifie aussi la formation, la durée, le rythme et la date de début. |

## Première utilisation

1. Ouvrez le dossier complet `auto-emploi` dans Codex. Il contient les deux skills, leurs procédures et le programme de suivi. Pour le registre, installez Python 3.11 ou 3.12.
2. Indiquez à Codex où trouver votre CV et décrivez votre recherche. Demandez-lui de préparer les deux fichiers ci-dessous à partir des modèles. Remplissez uniquement les faits qui correspondent à votre parcours.

   | Fichier personnel | Ce qu’il contient |
   | --- | --- |
   | `data/criteres.md` | Métiers, contrats, lieux et conditions acceptables. Exemple fictif : « CDI en logistique à Lille, accessible en transports, prise de poste possible à partir de 7 h. » [Modèle de critères](../../data/criteres.example.md) |
   | `cvgen/profile_master.yaml` | Expériences, compétences et réalisations vérifiables. Exemple fictif : « Stage de six mois en entrepôt, contrôle des écarts d’inventaire. » [Modèle de profil](../../cvgen/profile_master.example.yaml) |

3. À la racine du projet, initialisez une fois le registre avec `python candidature_registry.py init`, ou demandez à Codex de le faire. Si le registre existe déjà, utilisez-le tel quel.
4. Dans un chat du projet, copiez par exemple `$recherche-cdi Cherche un CDI en logistique à Lille et vérifie les horaires.` Pour une alternance, essayez `$recherche-alternance Cherche un contrat de douze mois en data à Lyon et indique les rythmes à confirmer.` Codex a besoin d’un accès aux sites d’emploi pour vérifier des annonces réelles.

Le bilan se trouve sous `outputs/`. Il précise les annonces vérifiées et les éventuels sites inaccessibles. Le registre commun permet de retrouver une offre déjà proposée lors d’un passage précédent. Pour recevoir les prochains bilans automatiquement, consultez le [guide de programmation](../../automations/README.md).
