# Contribuer à ToilettePrincesse

Merci de contribuer à l’adaptation québécoise de Twilight Princess! Les corrections de texte, propositions de vocabulaire, essais en jeu et améliorations des outils sont les bienvenus.

## Branches et pull requests

- `main` contient les versions retenues pour publication. Les changements y arrivent par pull request après validation.
- `dev` sert à intégrer et essayer les changements avant publication.
- Crée une branche à partir de `dev` : `fix/description`, `feat/description` ou `docs/description`.
- Ouvre normalement ta pull request vers **`dev`**. Pour une publication, le responsable ouvre une pull request de `dev` vers `main`.
- Depuis un fork, sélectionne aussi `dev` comme branche de destination.

```powershell
git switch dev
git pull --ff-only origin dev
git switch -c fix/description
```

Garde chaque pull request centrée sur un changement. Décris le résultat attendu, les vérifications effectuées et les limites connues. Une proposition importante de renommage ou de comportement mérite une issue avant sa réalisation.

## Adaptation linguistique

Consulte d’abord les catégories de `glossary/` et les exemples du [README](README.md). Respecte les noms déjà retenus, le sens du dialogue et la voix du personnage. Le québécois doit rester naturel et lisible; adapte le registre au contexte. L’interface tutoie le joueur.

- Utilise `automatic: false` pour les expressions ambiguës ou qui nécessitent une validation en contexte.
- Pour une correction ciblée, utilise `tools/patch.py set` et conserve les empreintes de référence.
- Conserve exactement les codes de contrôle entre accolades, les boutons et les valeurs dynamiques.
- Vérifie les accords, les retours à la ligne et la largeur des textes.
- N’approuve pas les candidats d’interface en bloc : confirme les index dans leur contexte.

Les adaptations manuelles ont priorité sur le glossaire. Consulte le README pour les commandes de recherche, de prévisualisation et de génération.

## Vérifications

Depuis la racine du dépôt, avec Python 3.9 ou plus récent :

```powershell
python -m unittest discover -s tools -p "test_*.py" -v
```

Ces tests utilisent des données synthétiques et le glossaire du dépôt; ils ne nécessitent ni ressources du jeu ni installation de `gclib`. GitHub Actions les exécute sur Python 3.9 et 3.13 pour les pull requests vers `dev` et `main`.

Pour les outils Python, ajoute ou adapte un test lorsqu’il permet de vérifier un comportement ou une régression. Pour les textes, vérifie les exemples concernés et signale les essais en jeu restant à faire.

Si tu possèdes les ressources nécessaires, suis la procédure du README pour générer le mod, puis teste le changement dans Dusklight. **Les tests automatisés ne confirment pas le rendu en jeu.** Indique explicitement dans ta pull request si cette vérification n’a pas été faite.

## Fichiers à partager

Partage uniquement les scripts, le glossaire, les adaptations originales et la documentation. Les ressources du jeu et les fichiers générés restent locaux : images disque, archives extraites, BMG, exports intégraux, rapports reproduisant les dialogues et paquets `.dusk`.

Avant d’envoyer tes commits, vérifie `git diff --cached` et `git status --short`. Ne contourne pas les exclusions avec `git add -f`. La licence MIT du dépôt s’applique aux contributions originales; elle ne couvre pas les ressources de Nintendo.

## Signaler un problème

Utilise le modèle d’[anomalie](https://github.com/shocktubeM81/ToilettePrincesse/issues/new/choose). Indique la version, la scène ou le menu, le résultat attendu et les étapes pour reproduire le problème. Fournis le nom du BMG et l’index INF1 si tu les connais, sans joindre d’export intégral.

Pour proposer une expression ou un nom, indique son contexte et vérifie les propositions existantes avant d’ouvrir une issue.
