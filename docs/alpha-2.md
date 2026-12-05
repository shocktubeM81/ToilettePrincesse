# Deuxième essai — v0.1.0-alpha.2

Cette préversion corrige les problèmes relevés pendant le premier essai local,
dont le paquet affichait encore `0.0.1`. Aucune version `0.1.0` n'a été publiée.
Le suffixe `alpha.2` identifie le nouveau paquet sans annoncer une version stable.
Le suivi global reste dans [#1](https://github.com/shocktubeM81/ToilettePrincesse/issues/1).

## Correctifs préparés

| Suivi | Ressource / index INF1 | Correction |
|---|---|---|
| #7, OBS-015 à OBS-017 | `zel_08.bmg`, 941–943 (ID 6501–6503) | Réécriture du facteur, y compris la deuxième page de sa présentation. Les formulations incohérentes sont déjà présentes dans les sources locales, avant application du glossaire. |
| #5, OBS-003 | `zel_00.bmg`, 134 (ID 135) | Message d'acquisition « gros cœur » et tutoiement, avec une mise en page manuelle. Le moteur refuse à juste titre de supprimer un saut de ligne lors d'une contraction automatique. |
| #4, OBS-007 | `zel_00.bmg`, 1150 (ID 1151) | Variante source sans accent `DIONEA` reconnue ; titre adapté et proposition de sous-titre « allergie du Crépuscule ». |
| #6, OBS-018 | `zel_00.bmg`, captures d'insectes 292–315 | Accord « Cette bebitte en or » ; tutoiement et référence au menu Aventure autorisés sur ces messages système. |
| #3, OBS-010 | `zel_00.bmg`, 973 (ID 974) | Confirmation de sauvegarde autorisée pour afficher « Tu veux-tu sauvegarder? ». |
| OBS-006 | `zel_00.bmg`, 88, 992, 1144 | Variante source `Ecran de quête` sans accent reconnue ; ces titres sont autorisés pour afficher « Aventure ». |
| #3 | `zel_00.bmg`, 1252 (ID 1253) | Deuxième variante de l'aide de sauvegarde autorisée, en conservant l'icône du bouton. |

Les adaptations manuelles gardent les empreintes des BMG sources et les codes
de contrôle. Les règles d'interface restent limitées aux index explicitement
autorisés. Les protections de remplacement du moteur ne sont pas assouplies.

Les propositions de texte restent à relire et à vérifier dans Dusklight, notamment
le ton du facteur, la largeur du nom du boss et son nouveau sous-titre.

## Construire le paquet local

Depuis un dépôt contenant les ressources françaises extraites de sa propre copie :

```bash
python -m unittest discover -s tools -v
python tools/patch.py apply --glossary
python tools/build.py
python -m zipfile -t dist/ToilettePrincesse.dusk
```

Conserver le commit du code et le SHA-256 du paquet. Le manifeste du paquet doit
afficher `0.1.0-alpha.2`, afin de le distinguer du premier essai.

## Retest en jeu

- [ ] Vérifier la version affichée et l'empreinte du fichier installé.
- [ ] Relire les trois répliques du facteur, y compris sa présentation complète.
- [ ] Obtenir un gros cœur : nom, tutoiement, couleurs et texte non tronqué.
- [ ] Revoir l'introduction de Dionéa : nom, sous-titre et largeur des deux lignes.
- [ ] Capturer un scarabée et un autre insecte : accord, sexe, couleurs et menu Aventure.
- [ ] Ouvrir le menu Aventure et les deux présentations de confirmation de sauvegarde.
- [ ] Sauvegarder, quitter puis recharger ; relire les textes adaptés.
- [ ] Vérifier que les messages de pêche du premier essai restent corrects.

Les tests Python et la reconstruction des BMG ne valident pas à eux seuls la
largeur en pixels, la progression ou les sauvegardes. Les issues restent ouvertes
jusqu'au retest correspondant.

Comme pour le premier essai, publier les scripts, les règles et les adaptations
originales seulement. Garder les BMG reconstruits et le paquet `.dusk` privés.
