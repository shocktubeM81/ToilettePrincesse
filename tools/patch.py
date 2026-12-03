"""Rechercher, enregistrer et appliquer des adaptations de dialogues."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from bmg import read_bmg, patch_bmg

ROOT = Path(__file__).resolve().parents[1]
EXTRACTED = ROOT / "extracted"
PATCHES = ROOT / "translations" / "patches.json"

def inventory():
    return json.loads((EXTRACTED / "inventory.json").read_text(encoding="utf-8"))

def lookup(name):
    matches = [e for e in inventory() if Path(e["entry"]).name == name]
    if len(matches) != 1:
        raise ValueError(f"BMG introuvable ou ambigu : {name}")
    return matches[0]

def source(entry):
    return (EXTRACTED / entry["extracted"]).read_bytes()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def load_patches():
    if not PATCHES.exists():
        return {}
    return json.loads(PATCHES.read_text(encoding="utf-8"))

def find(query, limit):
    count = 0
    for entry in inventory():
        name = Path(entry["entry"]).name
        parsed = read_bmg(source(entry))
        for message in parsed["messages"]:
            if query.casefold() in message["text"].casefold():
                print(f"{name} | index={message['index']} | id={message['id']} | {message['text']!r}")
                count += 1
                if count >= limit:
                    return
    print(f"{count} résultat(s).")

def set_patch(name, index, text):
    entry = lookup(name)
    data = source(entry)
    patch_bmg(data, {index: text})
    patches = load_patches()
    record = patches.setdefault(name, {"sha256": digest(data), "messages": {}})
    if record["sha256"] != digest(data):
        raise ValueError(f"Version du BMG différente : {name}")
    record["messages"][str(index)] = text
    PATCHES.parent.mkdir(parents=True, exist_ok=True)
    PATCHES.write_text(json.dumps(patches, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Adaptation enregistrée : {name}, index {index}")

def apply(use_glossary=False):
    patches = load_patches()
    if use_glossary:
        from glossary import generate
        for name, data, changes in generate(inventory(), source):
            record = patches.setdefault(name, {"sha256": digest(data), "messages": {}})
            if record["sha256"] != digest(data):
                raise ValueError(f"Version du BMG différente : {name}")
            manual = record["messages"]
            for index, (_, new) in changes.items():
                if str(index) in manual and manual[str(index)] != new:
                    print(f"Priorité à l'adaptation manuelle : {name} index={index}")
                manual.setdefault(str(index), new)
            print(f"Glossaire : {name}, {len(changes)} message(s) concerné(s)")

    if not patches:
        raise ValueError("Aucune adaptation enregistrée")
    pending = []
    for name, record in patches.items():
        entry = lookup(name)
        data = source(entry)
        if record["sha256"] != digest(data):
            raise ValueError(f"Version du BMG différente : {name}")
        rebuilt = patch_bmg(data, {int(k): v for k, v in record["messages"].items()})
        if rebuilt == data:
            continue
        relative = Path(entry["archive"]).with_suffix("") / entry["root"] / entry["entry"]
        pending.append((relative, rebuilt))
    if not pending:
        raise ValueError("Aucun texte différent de l'original")
    # This directory is reserved for generated French message overlays.
    generated = ROOT / "overlay" / "res" / "Msgfr"
    for relative, _ in pending:
        if relative.parts[:2] != ("res", "Msgfr"):
            raise ValueError(f"Chemin de message inattendu : {relative}")
    if generated.exists():
        import shutil
        shutil.rmtree(generated)
    for relative, data in pending:
        dest = ROOT / "overlay" / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(f"overlay/{relative.as_posix()} ({len(data)} octets)")

def readable_text(text, preserve_lines=False):
    """Vue de lecture seulement : les données BMG ne sont pas modifiées."""
    def render(match):
        token = match.group()
        if token == "{{":
            return "{"
        if token == "}}":
            return "}"
        if token.startswith("{byte:"):
            return "\ufffd"
        # Séparateurs de pages observés dans les dialogues.
        if token.startswith("{1a07000007"):
            return "\n\n"
        # Indications de boutons observées ; ne pas inventer leur identité.
        if token in ("{1a05000010}", "{1a0500000f}"):
            return "[bouton]"
        return ""
    text = re.sub(r"\{\{|\}\}|\{1a[0-9a-fA-F]*\}|\{byte:[0-9a-fA-F]{2}\}", render, text)
    if preserve_lines:
        return text.strip()
    paragraphs = re.split(r"\n\s*\n", text)
    return "\n\n".join(" ".join(p.split()) for p in paragraphs if p.strip())


def preview_glossary(limit, output=None, readable=False, revised_only=False, preserve_lines=False):
    from glossary import generate
    total = shown = 0
    lines = []
    for name, _, changes in generate(inventory(), source):
        total += len(changes)
        for index, (old, new) in changes.items():
            if shown >= limit:
                continue
            lines.append(f"{name} | index={index}")
            if readable or revised_only:
                if not revised_only:
                    lines.extend(["AVANT", readable_text(old, preserve_lines), "", "APRÈS"])
                lines.extend([readable_text(new, preserve_lines), "", "-" * 72, ""])
            else:
                lines.extend([f"  - {old!r}", f"  + {new!r}"])
            shown += 1
    summary = f"{total} message(s) concernés; {shown} affichés. Aucun BMG modifié."
    lines.append(summary)
    report = "\n".join(lines) + "\n"
    if output:
        Path(output).write_text(report, encoding="utf-8-sig")
        print(f"Rapport : {output}\n{summary}")
    else:
        if hasattr(sys.stdout, "reconfigure") and not sys.stdout.isatty():
            sys.stdout.reconfigure(encoding="utf-8")
        print(report, end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    search = sub.add_parser("find")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=20)
    set_cmd = sub.add_parser("set")
    set_cmd.add_argument("file")
    set_cmd.add_argument("index", type=int)
    set_cmd.add_argument("text")
    apply_cmd = sub.add_parser("apply")
    apply_cmd.add_argument("--glossary", action="store_true", help="Appliquer également le glossaire")
    preview_cmd = sub.add_parser("preview-glossary")
    preview_cmd.add_argument("--limit", type=int, default=30)
    preview_cmd.add_argument("--readable", action="store_true", help="Texte clair avant/après")
    preview_cmd.add_argument("--revised-only", action="store_true", help="Seulement le texte adapté, sans codes")
    preview_cmd.add_argument("--preserve-lines", action="store_true", help="Conserver les retours à la ligne du jeu en mode lisible")
    preview_cmd.add_argument("--output", type=Path, help="Écrire directement un fichier UTF-8 avec BOM")
    args = parser.parse_args()
    try:
        if args.command == "find":
            find(args.query, args.limit)
        elif args.command == "set":
            set_patch(args.file, args.index, args.text)
        elif args.command == "preview-glossary":
            preview_glossary(args.limit, args.output, args.readable, args.revised_only, args.preserve_lines)
        else:
            apply(args.glossary)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Erreur : {error}\n")

if __name__ == "__main__":
    main()
