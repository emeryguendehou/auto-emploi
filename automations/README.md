# Programmer un bilan de recherche d’emploi

Ce dossier contient les consignes suivies pendant chaque recherche. Pour recevoir un bilan récurrent, créez une automatisation dans votre application Codex et rattachez-la au dossier local `auto-emploi`. Faites d’abord [un premier essai dans un chat](../.agents/skills/README.md) pour vérifier votre profil et vos critères.

| Bilan souhaité | Exemple d’horaire | Consigne à copier dans l’automatisation |
| --- | --- | --- |
| Alternances compatibles avec votre formation | Du lundi au vendredi à 3 h, heure de Paris | `$recherche-alternance Vérifie les nouvelles offres avec ma durée, mon rythme et ma disponibilité. Prépare le bilan pour relecture.` |
| CDI dans vos métiers cibles | Du lundi au vendredi à 4 h, heure de Paris | `$recherche-cdi Vérifie les nouveaux CDI correspondant à mon profil. Prépare le bilan et indique les candidatures à examiner.` |

Choisissez des horaires où votre machine peut exécuter Codex et espacez les deux recherches pour qu’elles finissent d’écrire dans le registre à tour de rôle. Chaque exécution enregistre son bilan dans un sous-dossier de `outputs/`. Les consignes proposées préparent les dossiers pour votre relecture.

Pour comprendre ce que Codex vérifie, lisez la [procédure CDI](cdi.md), la [procédure alternance](alternance.md) ou les [règles communes de suivi](procedure.md). Le [guide illustré](../docs/automatisations.md#quatre-exemples-de-décisions) montre comment une annonce arrive dans le bilan.
