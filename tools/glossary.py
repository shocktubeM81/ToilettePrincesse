"""Remplacements terminologiques locaux, sans publier les dialogues sources."""
import json
import re
from pathlib import Path

from bmg import read_bmg

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY_DIR = ROOT / "glossary"
GLOSSARY_SECTIONS = ("places", "peoples", "characters", "enemies", "items", "expressions", "vocabulary")


def load_glossary(directory=GLOSSARY_DIR):
    """Charger les catégories dans leur ordre historique."""
    document = {}
    for section in GLOSSARY_SECTIONS:
        path = directory / f"{section}.json"
        entries = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(entries, list):
            raise ValueError(f"Une liste JSON est attendue dans {path}")
        document[section] = entries
    return document

def contextual_document(document):
    """Vue réservée aux aperçus : activer uniquement les entrées contextuelles."""
    return {
        **{section: [] for section in GLOSSARY_SECTIONS},
        **{
            section: [
                {**entry, "automatic": True}
                for entry in document.get(section, [])
                if not entry.get("automatic", False)
            ]
            for section in ("expressions", "vocabulary")
        },
    }


def compile_rules(document):
    rules = {}
    case_sensitive = set()
    def add(old, new, proper=False):
        key = old.casefold()
        value = (old, new, proper)
        if key in rules and rules[key] != value:
            raise ValueError(f"Règle en conflit : {old}")
        rules[key] = value
    for place in document["places"]:
        add(place["original"], place["localized"], True)
        for key, old in place.get("original_demonym", {}).items():
            add(old, place["demonym"][key])
        for term in place.get("terms", []):
            add(term["original"], term["localized"], term.get("proper", False))
    for people in document.get("peoples", []):
        for form in people["forms"]:
            add(form["original"], form["localized"])
    for character in document.get("characters", []) + document.get("enemies", []) + document.get("items", []):
        if character.get("automatic", True):
            add(character["original"], character["localized"], character.get("proper", True))
            if character.get("case_sensitive", False):
                case_sensitive.add(character["original"].casefold())
        for term in character.get("terms", []):
            add(term["original"], term["localized"], term.get("proper", False))
            if term.get("case_sensitive", False):
                case_sensitive.add(term["original"].casefold())
    # Les variantes contextuelles restent elles aussi manuelles.
    for entry in document.get("expressions", []) + document.get("vocabulary", []):
        if not entry.get("automatic", False):
            continue
        add(entry["original"], entry["localized"], entry.get("proper", False))
        for term in entry.get("terms", []):
            add(term["original"], term["localized"], term.get("proper", False))
    if not rules:
        raise ValueError("Glossaire vide")
    # Longer expressions take precedence. Match across ordinary spaces/newlines,
    # but keep original separators when the replacement has the same word count.
    def pattern(old):
        exact = r"[ \n]+".join(re.escape(word) for word in old.split())
        if old.casefold() in case_sensitive:
            upper = r"[ \n]+".join(re.escape(word) for word in old.upper().split())
            return "(?-i:" + exact + "|" + upper + ")"
        return exact
    patterns = [pattern(old)
                for old, _, _ in sorted(rules.values(), key=lambda r: -len(r[0]))]
    expression = re.compile(r"(?<!\w)(?:" + "|".join(patterns) + r")(?!\w)", re.IGNORECASE)
    return rules, expression

def rule_groups(document):
    """Associer les variantes grammaticales à leur entrée du glossaire."""
    groups = {}
    def register(category, entry, terms):
        group = (category, entry["original"], entry["localized"])
        for old in terms:
            key = old.casefold()
            groups.setdefault(key, set()).add(group)
    for entry in document["places"]:
        register("lieux", entry, [entry["original"],
            *entry.get("original_demonym", {}).values(),
            *(term["original"] for term in entry.get("terms", []))])
    for entry in document.get("peoples", []):
        forms = entry["forms"]
        if forms:
            register("peuples", forms[0], [form["original"] for form in forms])
    for section, category in (("characters", "personnages"),
                              ("enemies", "monstres"), ("items", "objets"),
                              ("expressions", "expressions"), ("vocabulary", "vocabulaire")):
        for entry in document.get(section, []):
            register(category, entry, [entry["original"],
                *(term["original"] for term in entry.get("terms", []))])
    return groups


def substitute(text, compiled, matched=None):
    rules, expression = compiled
    def replace(match):
        original = match.group()
        key = re.sub(r"[ \n]+", " ", original).casefold()
        _, new, proper = rules[key]
        if original.isupper():
            new = new.upper()
        elif not proper:
            new = new[:1].upper() + new[1:] if original[0].isupper() else new[:1].lower() + new[1:]
        separators = re.findall(r"[ \n]+", original)
        words = new.split()
        if len(words) >= len(separators) + 1:
            new = words[0] + "".join(sep + word for sep, word in zip(separators, words[1:]))
            remaining = words[len(separators) + 1:]
            if remaining:
                new += " " + " ".join(remaining)
        elif "\n" in original:
            # Do not remove a line break automatically.
            return original
        if matched is not None and new != original:
            matched.append((key, original, new))
        return new
    # Never substitute inside encoded control tokens.
    chunks = re.split(r"(\{1a[0-9a-fA-F]*\}|\{byte:[0-9a-fA-F]{2}\})", text)
    return "".join(chunk if i % 2 else expression.sub(replace, chunk)
                   for i, chunk in enumerate(chunks))

def generate(entries, source, *, document=None, include_matches=False):
    if document is None:
        document = load_glossary()
    compiled = compile_rules(document)
    for entry in entries:
        name = Path(entry["entry"]).name
        data = source(entry)
        parsed = read_bmg(data)
        if parsed["entry_size"] != 20:
            continue
        changes = {}
        for message in parsed["messages"]:
            old = message["text"]
            matched = [] if include_matches else None
            new = substitute(old, compiled, matched)
            if new != old:
                changes[message["index"]] = (old, new, matched) if include_matches else (old, new)
        if changes:
            yield name, data, changes
