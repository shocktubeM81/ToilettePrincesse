# ToilettePrincesse

Un projet de localisation en français québécois de Twilight Princess pour Dusklight. La même maudite belle aventure, mais avec du monde qui jase comme chez nous.

## État du projet

Prototype de mod constitué uniquement de ressources (asset-only). Aucun C++, CMake ni DLL. La conversion des messages BMG et les chemins d'overlay exacts restent à valider sur le jeu original.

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
