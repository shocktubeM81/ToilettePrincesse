# Configuration GitHub

## Activer la protection de main

Le fichier [main.json](../.github/rulesets/main.json) est une configuration à importer. **Sa présence dans le dépôt n’active aucune protection.**

1. Intégrer d’abord la pull request de configuration dans `dev`.
2. Attendre la réussite des vérifications **Tests (3.9)** et **Tests (3.13)**.
3. Ouvrir une pull request de `dev` vers `main` et attendre les mêmes vérifications.
4. Dans **Settings → Rules → Rulesets**, choisir **New ruleset → Import a ruleset** et importer le fichier `.github/rulesets/main.json` téléchargé depuis la branche de configuration ou `dev`.
5. Vérifier la cible `main`, le statut **Active**, les deux vérifications requises, puis cliquer sur **Create**.
6. Fusionner ensuite la pull request de publication lorsque les conditions sont satisfaites.

La règle impose une pull request, la résolution des discussions et la réussite des tests sur une branche à jour. Elle bloque la suppression de `main` et les push forcés. Aucun contournement n’est configuré. Le nombre d’approbations est à zéro pour permettre au responsable de fusionner ses propres pull requests; passer à une approbation lorsqu’un deuxième réviseur régulier participe.

Les identifiants de vérification du fichier correspondent aux noms des jobs dans `tests.yml`. Si ces noms changent, mettre à jour la règle active sur GitHub. Le fichier JSON utilise l’application GitHub Actions (ID 15368) comme source des vérifications.

## Organisation du travail

Conserver `main` comme branche par défaut et `dev` comme branche d’intégration. Les contributions ordinaires visent `dev`; les publications passent de `dev` vers `main`. Voir [CONTRIBUTING.md](../CONTRIBUTING.md).

Conserver la possibilité de créer un **merge commit** pour les pull requests de `dev` vers `main`, afin de préserver l’ascendance de la branche d’intégration. Éviter le squash de ces pull requests récurrentes. Les branches de travail peuvent être fusionnées par squash vers `dev`.

Ne pas activer une suppression automatique des branches fusionnées sans tenir compte de `dev`, qui est une branche permanente.

## Permissions de GitHub Actions

Le workflow de tests déclare seulement `contents: read`, ne reçoit aucun secret et ne publie aucun artefact. Il utilise `pull_request`, sans exécuter les contributions avec `pull_request_target`.

Dans **Settings → Actions → General**, conserver les permissions par défaut du jeton en lecture seule et laisser désactivée l’autorisation permettant aux workflows de créer et d’approuver des pull requests.
