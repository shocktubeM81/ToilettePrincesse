"""Rechercher, enregistrer et appliquer des adaptations de dialogues."""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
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


def line_growth(old, new):
    """Repérer les lignes plus longues, en caractères visibles (pas en pixels)."""
    before = readable_text(old, preserve_lines=True).split("\n")
    after = readable_text(new, preserve_lines=True).split("\n")
    if len(before) != len(after):
        return None
    return [(i, len(a), len(b)) for i, (a, b) in
            enumerate(zip(before, after), 1) if len(b) > len(a)]


def growth_note(old, new):
    growth = line_growth(old, new)
    if growth is None:
        return "Mise en page modifiée : vérifier les retours à la ligne."
    if growth:
        return "Lignes allongées : " + ", ".join(
            f"L{i} {a} -> {b} (+{b-a})" for i, a, b in growth)
    return ""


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
            note = growth_note(old, new)
            if note:
                lines.append(note)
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


def term_report_filename(group):
    category, original, localized = group
    label = original + " - " + localized
    ascii_label = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", ascii_label).strip("-")[:100] or "terme"
    suffix = hashlib.sha256(json.dumps(group, ensure_ascii=False).encode("utf-8")).hexdigest()[:10]
    return f"{slug}-{suffix}.txt"


def write_term_reports(directory, entries, source_fn, document, by_rule=False, preserve_lines=False, contextual=False):
    from glossary import compile_rules, generate, rule_groups
    directory = Path(directory)
    if directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
        raise ValueError(f"Dossier non vide : {directory}. Choisissez un autre dossier pour conserver vos notes.")
    rules, _ = compile_rules(document, include_interface=bool(document.get("interface")))
    owners = rule_groups(document)
    grouped = {}
    width_warnings = []
    for name, _, changes in generate(entries, source_fn, document=document, include_matches=True):
        for index, (old, new, matches) in changes.items():
            note = growth_note(old, new)
            if note:
                growth = line_growth(old, new)
                priority = max((b - a for _, a, b in growth), default=0) if growth is not None else float("inf")
                width_warnings.append((priority, name, index, old, new, note))
            per_group = {}
            for key, original, localized in matches:
                entry_original, entry_localized, _ = rules[key]
                groups = owners.get(key, {("autres", entry_original, entry_localized)})
                if by_rule:
                    groups = {("regles", entry_original, entry_localized)}
                for group in groups:
                    per_group.setdefault(group, []).append((original, localized))
            for group, occurrences in per_group.items():
                grouped.setdefault(group, []).append((name, index, old, new, occurrences))
    directory.mkdir(parents=True, exist_ok=True)
    index_lines = ["RÉVISION DU GLOSSAIRE — INDEX", "", "Un même message peut figurer dans plusieurs rapports.", ""]
    if contextual:
        index_lines.extend(["SUGGESTIONS CONTEXTUELLES — ne sont jamais appliquées automatiquement.", ""])
    for group, messages in sorted(grouped.items(), key=lambda pair: tuple(x.casefold() for x in pair[0])):
        category, original, localized = group
        filename = term_report_filename(group)
        relative = Path(category) / filename
        destination = directory / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        occurrences = sum(len(msg[4]) for msg in messages)
        lines = [f"{original} -> {localized}", f"{len(messages)} message(s) | {occurrences} remplacement(s)", "",
                 ("Les textes APRÈS sont des suggestions contextuelles à valider." if contextual else
                  "Les textes APRÈS incluent tous les remplacements automatiques du glossaire."), ""]
        for name, index, old, new, matches in messages:
            lines.append(f"{name} | index={index}")
            note = growth_note(old, new)
            if note:
                lines.append(note)
            lines.append("Remplacements de ce terme :")
            for before, after in matches:
                lines.append(f"  {readable_text(before)} -> {readable_text(after)}")
            lines.extend(["", "AVANT", readable_text(old, preserve_lines), "", "APRÈS",
                          readable_text(new, preserve_lines), "", "-" * 72, ""])
        destination.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
        index_lines.append(f"{original} -> {localized} | {len(messages)} message(s) | {relative.as_posix()}")
    width_lines = [
        "VÉRIFICATION DE LA LARGEUR — GLOSSAIRE",
        "Comparaison en caractères visibles, pas en pixels.",
        "Une ligne plus longue est un risque, pas une preuve de débordement.",
        "Les codes de contrôle, icônes et textes dynamiques ne sont pas mesurés exactement.",
        f"{len(width_warnings)} message(s) à vérifier.", "",
    ]
    for _, name, index, old, new, note in sorted(
            width_warnings, key=lambda item: (-item[0], item[1], item[2])):
        width_lines.extend([f"{name} | index={index}", note, "", "AVANT",
                            readable_text(old, True), "", "APRÈS", readable_text(new, True),
                            "", "-" * 72, ""])
    (directory / "LARGEUR.txt").write_text("\n".join(width_lines) + "\n", encoding="utf-8-sig")
    (directory / "INDEX.txt").write_text("\n".join(index_lines) + "\n", encoding="utf-8-sig")
    return len(grouped)


def preview_interface(output):
    from glossary import (approved_interface_indices, compile_rules,
                          interface_candidates, load_glossary, load_interface_scope)
    document = load_glossary()
    normal = compile_rules(document)
    interface = compile_rules(document, include_interface=True)
    scope = load_interface_scope()
    rows = []
    for entry in inventory():
        name = Path(entry["entry"]).name
        data = source(entry)
        parsed = read_bmg(data)
        if parsed["entry_size"] != 20:
            continue
        approved = approved_interface_indices(scope, name, data, parsed)
        for message, revised in interface_candidates(parsed, normal, interface):
            old = message["text"]
            index = message["index"]
            title = bool(re.search(r"appuyez", old, re.IGNORECASE) and
                         re.search(r"start", old, re.IGNORECASE))
            rows.append((not title, name, index, message["id"], old, revised, index in approved))
    lines = ["INTERFACE — CANDIDATS À VÉRIFIER", "",
             "Les candidats peuvent contenir des dialogues. Seuls les index approuvés seront modifiés.",
             "Les messages contenant Appuyez et START sont présentés en premier.", ""]
    for _, name, index, mid, old, new, approved in sorted(rows):
        lines.extend([f"{name} | index={index} | id={mid} | " +
                      ("APPROUVÉ" if approved else "À VÉRIFIER"),
                      growth_note(old, new), "AVANT", readable_text(old, True),
                      "", "APRÈS", readable_text(new, True), "", "-" * 72, ""])
    Path(output).write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    print(f"{len(rows)} candidat(s) : {output}. Aucun BMG modifié.")


def approve_interface(name, indices):
    from glossary import (INTERFACE_SCOPE, compile_rules, interface_candidates,
                          load_glossary, load_interface_scope, approved_interface_indices)
    entry = lookup(name)
    data = source(entry)
    parsed = read_bmg(data)
    if parsed["entry_size"] != 20:
        raise ValueError("BMG non modifiable")
    document = load_glossary()
    candidates = {message["index"] for message, _ in interface_candidates(
        parsed, compile_rules(document), compile_rules(document, include_interface=True))}
    if not set(indices) <= candidates:
        raise ValueError("Index absent des candidats d'interface")
    scope = load_interface_scope()
    approved = approved_interface_indices(scope, name, data, parsed)
    scope[name] = {"sha256": digest(data), "indices": sorted(approved | set(indices))}
    INTERFACE_SCOPE.parent.mkdir(parents=True, exist_ok=True)
    INTERFACE_SCOPE.write_text(json.dumps(scope, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{name} : {len(scope[name]['indices'])} message(s) d'interface autorisé(s).")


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
    terms_cmd = sub.add_parser("preview-terms", help="Un rapport comparatif par terme du glossaire")
    terms_cmd.add_argument("--output-dir", type=Path, default=Path("preview-par-terme"))
    terms_cmd.add_argument("--by-rule", action="store_true", help="Un rapport par règle exacte plutôt que par entrée")
    terms_cmd.add_argument("--preserve-lines", action="store_true")
    terms_cmd.add_argument("--contextual", action="store_true", help="Prévisualiser uniquement les entrées linguistiques contextuelles, sans les appliquer")
    interface_cmd = sub.add_parser("preview-interface", help="Repérer les candidats au tutoiement")
    interface_cmd.add_argument("--output", type=Path, default=Path("preview-interface.txt"))
    approve_cmd = sub.add_parser("approve-interface", help="Autoriser les index d\'interface confirmés")
    approve_cmd.add_argument("file")
    approve_cmd.add_argument("indices", type=int, nargs="+")
    args = parser.parse_args()
    try:
        if args.command == "find":
            find(args.query, args.limit)
        elif args.command == "set":
            set_patch(args.file, args.index, args.text)
        elif args.command == "preview-interface":
            preview_interface(args.output)
        elif args.command == "approve-interface":
            approve_interface(args.file, args.indices)
        elif args.command == "preview-glossary":
            preview_glossary(args.limit, args.output, args.readable, args.revised_only, args.preserve_lines)
        elif args.command == "preview-terms":
            from glossary import contextual_document, load_glossary
            document = load_glossary()
            if args.contextual:
                document = contextual_document(document)
            count = write_term_reports(args.output_dir, inventory(), source, document, args.by_rule, args.preserve_lines, args.contextual)
            print(f"{count} rapport(s) dans {args.output_dir}. Aucun BMG modifié.")
        else:
            apply(args.glossary)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Erreur : {error}\n")

if __name__ == "__main__":
    main()
