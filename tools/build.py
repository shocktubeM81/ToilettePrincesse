"""Assembler un mod Dusklight sans compilation native."""
import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]

def build(allow_empty=False):
    manifest = ROOT / "mod.json"
    metadata = json.loads(manifest.read_text(encoding="utf-8-sig"))
    for key in ("id", "name", "version"):
        if not isinstance(metadata.get(key), str) or not metadata[key].strip():
            raise ValueError(f"Champ manquant dans mod.json : {key}")

    overlay = ROOT / "overlay"
    files = sorted(p for p in overlay.rglob("*") if p.is_file())
    if not files and not allow_empty:
        raise ValueError("Aucun fichier dans overlay/. Utilisez --manifest-only pour tester le manifeste seul.")

    destination = ROOT / "dist" / "ToilettePrincesse.dusk"
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(".tmp")
    try:
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("mod.json", json.dumps(metadata, ensure_ascii=False, indent=2).encode("utf-8"))
            for path in files:
                archive.write(path, path.relative_to(ROOT).as_posix())
        with ZipFile(temporary) as archive:
            if archive.testzip() is not None:
                raise ValueError("Archive ZIP invalide.")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"{destination} ({len(files)} fichier(s) de remplacement)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-only", action="store_true",
                        help="Autoriser un paquet sans overlay pour tester le chargement.")
    args = parser.parse_args()
    try:
        build(args.manifest_only)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Erreur : {error}\n")
