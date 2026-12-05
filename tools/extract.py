"""Extraire les BMG des archives de messages originales, sans les modifier."""
import json
from pathlib import Path

from gclib.rarc import RARC

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "original"
EXTRACTED = ROOT / "extracted"

def safe_name(name):
    if not name or name in (".", "..") or any(c in name for c in "/\\:"):
        raise ValueError(f"Nom inattendu dans une archive : {name!r}")
    return name

def messages(node, prefix, ancestors=frozenset()):
    if id(node) in ancestors:
        raise ValueError("Cycle dans l'arborescence RARC")
    ancestors = ancestors | {id(node)}
    for entry in node.files:
        if entry.name in (".", ".."):
            continue
        path = prefix / safe_name(entry.name)
        if entry.is_dir:
            yield from messages(entry.node, path, ancestors)
        elif entry.name.lower().endswith(".bmg"):
            entry.decompress_data_if_necessary()
            yield path, entry.data.getvalue()

def main():
    archives = sorted(p for p in ORIGINAL.rglob("*.arc")
                      if p.name.lower().startswith("bmgres"))
    if not archives:
        raise SystemExit("Aucune archive bmgres*.arc dans original/. Vérifiez les fichiers extraits avec Dolphin.")
    inventory = []
    failures = []
    for source in archives:
        rel = source.relative_to(ORIGINAL)
        try:
            archive = RARC(source)
            root = archive.nodes[0]
            root_name = safe_name(root.name)
            print(f"{rel} [racine : {root_name}]")
            for inner, data in messages(root, Path()):
                if not data.startswith(b"MESGbmg1"):
                    raise ValueError(f"Signature BMG inattendue : {inner}")
                relative = rel.with_suffix("") / inner
                dest = EXTRACTED / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                inventory.append({"archive": rel.as_posix(), "root": root_name,
                                  "entry": inner.as_posix(), "extracted": relative.as_posix(),
                                  "bytes": len(data)})
                print(f"  {inner} ({len(data)} octets)")
        except Exception as error:
            failures.append(str(rel))
            print(f"  ERREUR : {type(error).__name__}: {error}")
    EXTRACTED.mkdir(parents=True, exist_ok=True)
    (EXTRACTED / "inventory.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n{len(inventory)} BMG extraits; {len(failures)} archive(s) en erreur.")
    if failures or not inventory:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
