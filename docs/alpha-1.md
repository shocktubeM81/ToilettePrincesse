# Plan d'essai — v0.1.0-alpha.1

Suivi : [issue #1](https://github.com/shocktubeM81/ToilettePrincesse/issues/1).

## Périmètre

Première version expérimentale fondée sur les substitutions du glossaire. Priorité à l'écran titre, aux menus, à l'introduction, au village de St-Lin et à la pêche. Aucune obligation de terminer le premier temple. Les techniques de combat et la réécriture des dialogues restent hors périmètre. Le glossaire général peut néanmoins modifier des termes partout dans le jeu.

## Avant chaque essai

Travailler sur `dev` et utiliser une sauvegarde distincte ou une copie de secours. Conserver les ressources originales intactes.

```bash
git pull --ff-only
git rev-parse HEAD
python -m unittest discover -s tools -v
python tools/patch.py preview-interface
```

Vérifier les candidats du rapport local. Autoriser uniquement les index réellement associés à l'interface (la liste est vide au départ). Le texte START peut être dans une autre ressource que les BMG. Ne pas approuver des dialogues par erreur.

```bash
# Exemple de syntaxe : remplacer NOM.bmg et INDEX par les valeurs réelles.
# python tools/patch.py approve-interface NOM.bmg INDEX
python tools/patch.py apply --glossary
python tools/build.py
sha256sum dist/ToilettePrincesse.dusk
```

Si les ressources n'ont pas encore été extraites, suivre les instructions du README. Importer le paquet local dans Dusklight et vérifier que le mod est activé. Noter la version de Dusklight, la région/édition du jeu, le SHA du code et celui du paquet.

## Scénarios

| ID | Scénario | Vérification |
|---|---|---|
| T01 | Écran titre et chargement | Le mod se charge ; vérifier Pèse sur START si l'inscription est accessible aux outils. |
| T02 | Nouvelle partie et introduction | Textes affichés correctement ; progression possible. |
| T03 | St-Lin | Noms, objets, expressions et dialogues reconnaissables ; pas de texte indispensable tronqué. |
| T04 | Pêche | Canne, appâts, prises, barbotte, carnet selon ce qui est accessible. |
| T05 | Inventaire et acquisitions | Appellations, piasses, accords, codes de contrôle, commandes. |
| T06 | Sauvegarde | Sauvegarder, quitter et recharger sans perte de progression. |
| T07 | Exploration supplémentaire (facultatif) | Noter le dernier lieu atteint et les problèmes rencontrés. |

Statuts : réussi, échec, non testé. Consigner les écarts dans les issues.

## Gravité

- **Bloquant :** plantage attribuable au mod, progression impossible, sauvegarde corrompue ou instruction indispensable illisible. Corriger avant publication ou retirer la règle en cause.
- **Non bloquant :** débordement mineur, accord incorrect, traduction oubliée, formulation à améliorer. Documenter et poursuivre l'essai.

Ne pas inclure de transcription intégrale, d'archive BMG, d'image disque ou de paquet généré contenant les ressources originales dans les issues ou les releases. Donner plutôt un court extrait nécessaire, le contexte, l'index BMG si connu, et les étapes de reproduction.

## Compte rendu

À publier dans l'issue #1 :

- Date et testeur :
- Commit / SHA-256 du paquet :
- Version de Dusklight, plateforme, édition du jeu :
- Scénarios T01–T07 et statut :
- Dernier lieu atteint :
- Anomalies bloquantes :
- Liens des anomalies non bloquantes :
- Décision : publier / corriger et retester.

## Publication

Une fois les critères satisfaits, ajuster `mod.json` à la version cible, reconstruire et vérifier le paquet final local. Fusionner la PR vers `main`, vérifier que le code publié correspond à celui testé, créer le tag `v0.1.0-alpha.1` et une release marquée **Pre-release**. Indiquer clairement les limites et les anomalies connues.

Publier le code source, les règles et les contributions originales seulement. Les utilisateurs reconstruisent le mod depuis leurs propres ressources françaises. Ne pas joindre le `.dusk` actuel, car il contient les BMG reconstruits.
