# ToilettePrincesse

Correctifs et procédure du prochain essai : [v0.1.0-alpha.2](docs/alpha-2.md).

Un projet de localisation en français québécois de Twilight Princess pour Dusklight. La même maudite belle aventure, mais avec du monde qui jase comme chez nous.

## État du projet

Prototype de mod constitué uniquement de ressources (asset-only). Aucun C++, CMake ni DLL. Les dix BMG français ont été exportés localement. La reconstruction des BMG et le chargement des overlays restent à valider en jeu.

## Phase d'essai alpha

Objectif : première préversion jouable `v0.1.0-alpha.1`. Voir le [plan d'essai](docs/alpha-1.md) et le [suivi GitHub #1](https://github.com/shocktubeM81/ToilettePrincesse/issues/1). La traduction est expérimentale et incomplète ; la publication dépend des résultats en jeu.

## Organisation

- `original/` : ressources extraites de votre propre jeu (locales, ignorées par Git).
- `translations/` : modifications linguistiques originales.
- `tools/` : outils Python.
- `overlay/` : fichiers de remplacement générés localement, ignorés par Git.
- `dist/` : paquets générés localement, ignorés par Git.

## Premier test sous Windows

Python 3.9 ou plus récent suffit pour empaqueter le mod.

```powershell
python tools/build.py --manifest-only
```

Le fichier `dist/ToilettePrincesse.dusk` ne contient alors que le manifeste si aucun overlay n'existe. Il sert à tester la reconnaissance du mod, pas la traduction. Importez-le dans Dusklight, ou copiez-le dans `%APPDATA%\TwilitRealm\Dusklight\mods`.

Lorsque des fichiers de remplacement sont disponibles dans `overlay/` :

```powershell
python tools/build.py
```

## Ressources originales

Extraire les archives de messages françaises de sa propre copie du jeu, par exemple avec Dolphin. Conserver les chemins d'origine dans `original/`. L'emplacement attendu pour les archives françaises sur GameCube est `res/Msgfr/` ; vérifier l'édition réelle avant de générer les overlays.

La licence MIT s'applique au code et aux contributions originales du projet, pas aux ressources de Nintendo. Ne pas publier les images disque, archives extraites, transcriptions intégrales originales ou fichiers générés contenant ces ressources.

[Documentation des mods Dusklight](https://github.com/TwilitRealm/dusklight/blob/main/docs/modding.md)

## Localisation (prototype)

```powershell
python tools/extract.py
python tools/export.py
python tools/test_bmg.py
python tools/patch.py find "Toal"
```

Enregistrer une adaptation par nom de BMG et index INF1 affiché par la recherche :
`python tools/patch.py set zel_00.bmg INDEX "Nouveau texte"` (remplacer INDEX par un entier réel).
Les codes entre accolades doivent rester identiques. Les adaptations seules sont enregistrées
dans `translations/patches.json`, avec l'empreinte SHA-256 du BMG de référence.

```powershell
python tools/patch.py apply
python tools/build.py
```

`apply` régénère le dossier réservé `overlay/res/Msgfr/` ; ne pas y placer de fichiers manuels.
Le lecteur garde les fichiers originaux intacts. Les messages d'unités (STR1) ne sont pas
modifiables pour le moment. Ne publier que les contributions originales et les scripts,
pas les BMG reconstruits ni les exports intégraux.

## Glossaire

Le glossaire est réparti en dix fichiers JSON, chacun contenant une liste d’entrées :

- `glossary/places.json` : lieux et gentilés.
- `glossary/peoples.json` : peuples et espèces.
- `glossary/characters.json` : personnages.
- `glossary/enemies.json` : monstres et ennemis.
- `glossary/items.json` : objets et équipements.
- `glossary/expressions.json` : expressions et tournures québécoises.
- `glossary/vocabulary.json` : vocabulaire courant et variantes grammaticales.
- `glossary/syntax.json` : contractions, négations, pronoms et interjections.
- `glossary/fish.json` : poissons, appâts, matériel et termes de pêche.
- `glossary/interface.json` : menus et tutoiement des instructions au joueur.

Les outils chargent automatiquement toutes ces catégories.
Les personnages sont répertoriés par nom anglais, nom français et nom localisé. Les entrées
`automatic: false` nécessitent une adaptation manuelle en contexte (sauf leurs expressions
explicites dans `terms`), afin de ne pas remplacer des mots ordinaires comme « loyal »,
« prune », « lise » ou « yéti ». Les noms en attente d'attribution ne génèrent aucun remplacement.
Prévisualiser sans écrire de fichiers :

```powershell
python tools/patch.py preview-glossary
```

Générer les overlays en combinant le glossaire et les adaptations manuelles :

```powershell
python tools/patch.py apply --glossary
python tools/build.py
```

Les adaptations manuelles ont priorité. Les remplacements automatiques ne sont pas
enregistrés dans patches.json : ils sont calculés localement à chaque génération.
Vérifier les accords, les retours à la ligne et la largeur des textes en jeu.

### Expressions et registre

Dans `expressions.json`, `vocabulary.json` et `syntax.json`, `automatic: true` autorise une substitution et ses variantes
dans le glossaire automatique. `automatic: false` exclut aussi toutes ses variantes
de l'application automatique. Cette règle est propre aux trois catégories linguistiques ; les autres
catégories conservent leur comportement historique.

Pour consulter uniquement les propositions contextuelles (sans toucher aux BMG) :

```bash
python tools/patch.py preview-terms --contextual --preserve-lines --output-dir preview-par-terme-expressions
```

Les rapports conservent les index BMG et les avertissements de largeur. Les suggestions
sont à valider selon le personnage et le sens du dialogue, puis à enregistrer avec
`patch.py set` en conservant les codes de contrôle. Elles ne sont jamais intégrées
par `apply --glossary` tant que leur entrée reste contextuelle.

Les substitutions se font en une seule passe, sans réappliquer les règles au texte produit.
Les deux codes de couleur observés peuvent être traversés entre des mots pour conserver
les accords grammaticaux. Les boutons, valeurs dynamiques et autres codes restent des
frontières strictes. Les variantes colorées explicites conservent la séquence des codes
et le nombre de retours à la ligne. Les cas non pris en charge restent à vérifier en jeu.
Une expression plus longue d'un autre mode est protégée si elle commence par une règle
plus courte du mode actif (par exemple « Tu as du mal » face à « Tu as »).
Les conflits exacts entre traductions actives ou entre modes déclenchent une erreur.
Les repas, les changements de genre et les termes ambigus restent contextuels afin de
préserver le sens et les accords. Les variantes couvrent les formes courantes, mais ne
constituent pas un analyseur grammatical complet.

### Menus et tutoiement

Les règles d'interface ne sont jamais utilisées dans les messages non autorisés.
Le fichier `translations/interface_messages.json` contient les noms des BMG,
leur SHA-256 et les index INF1 confirmés. Il est initialement vide : les BMG originaux
ne sont pas inclus dans le dépôt.

```bash
python tools/patch.py preview-interface
# Après vérification du rapport preview-interface.txt :
# python tools/patch.py approve-interface zel_00.bmg INDEX [AUTRE_INDEX ...]
python tools/patch.py apply --glossary
```

Remplacer INDEX par les index réellement confirmés. Les candidats incluent parfois des
dialogues : ne pas les approuver en bloc sans vérification. Le rapport place les
messages contenant « Appuyez » et « START » en premier. Si START est encodé dans
un contrôle, la règle « Appuyez » s'applique seule et conserve ce contrôle.
Une empreinte différente ou un index invalide bloque l'application. Les autorisations
ne contiennent pas les textes originaux ; les rapports locaux restent ignorés par Git.
Les substitutions approuvées sont combinées avec le glossaire en une seule passe.
Pour retirer une autorisation, retirer l'index correspondant du fichier JSON.

### Largeur des textes

Les rapports du glossaire signalent les lignes dont le nombre de caractères visibles augmente.
`preview-terms` produit aussi `LARGEUR.txt`, un rapport de vérification trié par allongement maximal,
avec les textes avant/après et leurs retours à la ligne. Il s’agit d’un indicateur conservateur,
pas d’une mesure en pixels : la police, les icônes, les textes dynamiques et le type de boîte
peuvent modifier la largeur réelle. La validation dans Dusklight reste nécessaire.
