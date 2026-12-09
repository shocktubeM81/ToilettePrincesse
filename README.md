# ToilettePrincesse

Correctifs et procédure du prochain essai : [v0.1.0-alpha.2](docs/alpha-2.md).

Un projet de localisation en français québécois de Twilight Princess pour Dusklight. La même maudite belle aventure, mais avec du monde qui jase comme chez nous.

## Ce que vous téléchargez

**Ce dépôt et ses releases fournissent les outils et les instructions pour générer le mod. Ils ne fournissent pas un mod prêt à importer dans Dusklight.**

Vous devez disposer de votre propre copie du jeu, en extraire les ressources françaises, puis exécuter les outils du projet. Ils appliquent les adaptations et produisent localement le fichier `dist/ToilettePrincesse.dusk`, que vous pouvez ensuite importer dans Dusklight.

| Élément | Utilisation |
|---|---|
| Dépôt GitHub ou archive source d’une release | Scripts Python, glossaire et adaptations originales pour générer le mod. |
| `dist/ToilettePrincesse.dusk` généré sur votre ordinateur | Mod à importer dans Dusklight pour jouer avec l’adaptation. |

Les ressources originales du jeu ne sont pas fournies. Les BMG reconstruits et le `.dusk` qui les contient doivent rester locaux et ne doivent pas être joints aux releases publiques.

Une release marquée **Pre-release** identifie une version préliminaire des outils et des adaptations. Elle ne signifie pas que le mod est approuvé ou directement disponible dans le catalogue de Dusklight.

## État du projet

L’adaptation est expérimentale et incomplète. Le mod généré remplace des ressources de texte ; il ne nécessite aucune compilation C++ ni DLL. Les corrections préparées pour le deuxième essai doivent encore être vérifiées en jeu.

## Phase d'essai alpha

Essai en cours de préparation : `v0.1.0-alpha.2`. Voir le [plan d’essai alpha 2](docs/alpha-2.md) et le [suivi GitHub #1](https://github.com/shocktubeM81/ToilettePrincesse/issues/1).

## Organisation

- `original/` : ressources extraites de votre propre jeu (locales, ignorées par Git).
- `translations/` : modifications linguistiques originales.
- `tools/` : outils Python.
- `overlay/` : fichiers de remplacement générés localement, ignorés par Git.
- `dist/` : paquets générés localement, ignorés par Git.

## Générer le mod sous Windows

### 1. Préparer les outils et les ressources

- Télécharger et décompresser le code source de la version souhaitée, ou cloner le dépôt.
- Installer Python 3.9 ou plus récent et Git, requis pour installer la dépendance déclarée dans `requirements.txt`.
- Disposer de Dusklight et des ressources françaises extraites de sa propre copie du jeu, par exemple avec Dolphin.
- Placer les archives `bmgres*.arc` sous `original/res/Msgfr/`, en conservant leur arborescence.

Ouvrir PowerShell à la racine de cette copie du dépôt, à côté du README, puis installer les dépendances :

```powershell
python -m pip install -r requirements.txt
```

### 2. Extraire les ressources et générer les adaptations

```powershell
python tools/extract.py
python tools/export.py
python tools/test_bmg.py
python tools/patch.py apply --glossary
```

Arrêter la procédure et examiner le message si une commande échoue. Les adaptations ciblées et les autorisations d’interface vérifient les empreintes des BMG : des ressources différentes de celles attendues peuvent empêcher la génération.

### 3. Construire le paquet

Seulement si les étapes précédentes réussissent :

```powershell
python tools/build.py
python -m zipfile -t dist/ToilettePrincesse.dusk
```

Le résultat est `dist/ToilettePrincesse.dusk`. Les ressources originales restent intactes ; les fichiers de remplacement sont générés dans `overlay/`.

### 4. Installer et tester dans Dusklight

Fermer le jeu et Dusklight. Importer le nouveau `.dusk` dans Dusklight, ou le copier dans `%APPDATA%\TwilitRealm\Dusklight\mods`. Remplacer l’ancienne copie du mod ou la déplacer hors du dossier des mods. Relancer Dusklight, activer ToilettePrincesse et vérifier la version affichée.

Utiliser une sauvegarde de test ou conserver une copie de secours. Suivre le [plan alpha 2](docs/alpha-2.md) pour vérifier les corrections, les textes et la sauvegarde/rechargement.

### Mettre à jour le mod depuis une copie locale

Une copie locale du dépôt peut générer le mod dès qu’elle contient les ressources de votre propre jeu. Git synchronise le code, le glossaire et les adaptations ; il ne récupère pas les ressources du jeu ni les fichiers générés dans `extracted/`, `overlay/` ou `dist/`. **Un pull ne met pas à jour le mod déjà installé dans Dusklight.**

Dans GitHub Desktop, sélectionner le dépôt et la branche souhaitée, puis récupérer les changements avec **Fetch origin** et **Pull origin** si proposé. Ouvrir PowerShell dans cette même copie du dépôt. Si vous avez plusieurs copies locales, chacune possède ses propres ressources et paquets générés.

Si les ressources sont déjà extraites et que seuls le glossaire ou les adaptations ont changé :

```powershell
python tools/patch.py apply --glossary
```

**Seulement si cette commande réussit**, reconstruire et vérifier le paquet :

```powershell
python tools/build.py
python -m zipfile -t dist/ToilettePrincesse.dusk
```

Si les ressources n’ont pas encore été extraites dans cette copie, suivre d’abord la procédure complète ci-dessus. Réinstaller les dépendances si `requirements.txt` a changé. Remplacer ensuite le mod installé par le nouveau paquet provenant de cette même copie, puis vérifier les corrections en jeu.

Modifier seulement `mod.json`, télécharger les derniers scripts ou relancer uniquement `build.py` ne réapplique pas les nouvelles adaptations. En cas d’erreur de génération, ne pas installer le paquet : un ancien `.dusk` peut encore être présent dans `dist/`. Une archive ZIP valide et un numéro de version correct ne suffisent pas à confirmer que son contenu est à jour.

### Test facultatif du manifeste

Sans ressources du jeu ni overlay, cette commande permet seulement de tester la reconnaissance du paquet :

```powershell
python tools/build.py --manifest-only
```

Un paquet ne contenant que le manifeste ne traduit aucun texte. Si `overlay/` contient déjà des fichiers, la commande les inclut également.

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

## Contribuer

Les corrections de texte, essais en jeu et améliorations des outils sont les bienvenus. Consulte [CONTRIBUTING.md](CONTRIBUTING.md) pour travailler à partir de `dev`, préparer une pull request et lancer les tests. La [configuration GitHub](docs/github-configuration.md) décrit la protection prévue pour `main` et son activation.
