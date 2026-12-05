"""Exporter localement les dialogues BMG en JSON UTF-8."""
import json
from pathlib import Path
from bmg import read_bmg

ROOT = Path(__file__).resolve().parents[1]
EXTRACTED = ROOT / "extracted"

def main():
    inventory = EXTRACTED / "inventory.json"
    if not inventory.exists():
        raise SystemExit("Exécutez tools/extract.py avant l'export.")
    entries = json.loads(inventory.read_text(encoding="utf-8"))
    total = 0
    errors = 0
    for entry in entries:
        source = EXTRACTED / entry["extracted"]
        try:
            decoded = read_bmg(source.read_bytes())
            destination = EXTRACTED / "json" / Path(entry["extracted"]).with_suffix(".json")
            destination.parent.mkdir(parents=True, exist_ok=True)
            decoded["source"] = entry
            destination.write_text(json.dumps(decoded, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            for section in decoded["sections"]:
                if section["missing_padding"]:
                    print(f"{source.name}: {section['name']} — {section['missing_padding']} octets de padding absents, table complète")
            count = len(decoded["messages"])
            total += count
            print(f"{source.name}: {count} messages | groupe {decoded['group']} | encodage {decoded['encoding_flag']} | INF1 {decoded['entry_size']} octets | " + ", ".join(s["name"] for s in decoded["sections"]))
        except Exception as error:
            errors += 1
            print(f"{source.name}: ERREUR {type(error).__name__}: {error}")
    print(f"\n{total} messages exportés; {errors} fichier(s) en erreur.")
    if errors:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
