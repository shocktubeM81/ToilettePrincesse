"""Remplacements terminologiques locaux, sans publier les dialogues sources."""
import hashlib
import json
import re
from pathlib import Path

from bmg import read_bmg

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY_DIR = ROOT / "glossary"
GLOSSARY_SECTIONS = ("places", "peoples", "characters", "enemies", "items", "expressions", "vocabulary", "syntax", "fish", "interface")
INTERFACE_SCOPE = ROOT / "translations" / "interface_messages.json"
LINGUISTIC_SECTIONS = ("expressions", "vocabulary", "syntax")
# Only the two observed color controls may be crossed by a word separator.
# All dynamic values, buttons and other controls remain hard boundaries.
COLOR_CONTROL = r"\{1a06ff00000[01]\}"
COLOR_SEPARATOR = rf"(?:{COLOR_CONTROL})*[ \n]+(?:[ \n]|{COLOR_CONTROL})*"
CONTROL = r"\{1a[0-9a-fA-F]*\}|\{byte:[0-9a-fA-F]{2}\}"
HARD_CONTROL = r"\{1a(?!06ff00000[01]\})[0-9a-fA-F]*\}|\{byte:[0-9a-fA-F]{2}\}"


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

def linguistic_forms(document, automatic):
    """Retourner les formes linguistiques du mode choisi."""
    for section in LINGUISTIC_SECTIONS:
        for entry in document.get(section, []):
            if bool(entry.get("automatic", False)) != automatic:
                continue
            for form in (entry, *entry.get("terms", [])):
                yield (form["original"], form["localized"], form.get("proper", False))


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
            for section in LINGUISTIC_SECTIONS
        },
        "_protected": list(compile_rules(document, protect_context=False)[0].values()),
    }


def compile_rules(document, *, protect_context=True, include_interface=False):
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
    for character in document.get("characters", []) + document.get("enemies", []) + document.get("items", []) + document.get("fish", []):
        if character.get("automatic", True):
            add(character["original"], character["localized"], character.get("proper", True))
            if character.get("case_sensitive", False):
                case_sensitive.add(character["original"].casefold())
        for term in character.get("terms", []):
            add(term["original"], term["localized"], term.get("proper", False))
            if term.get("case_sensitive", False):
                case_sensitive.add(term["original"].casefold())
    # Les variantes contextuelles restent elles aussi manuelles.
    for old, new, proper in linguistic_forms(document, True):
        add(old, new, proper)
    if include_interface:
        for entry in document.get("interface", []):
            for form in (entry, *entry.get("terms", [])):
                add(form["original"], form["localized"], form.get("proper", False))
    if protect_context:
        # Une forme plus longue du mode opposé ne doit pas être absorbée par
        # une contraction plus courte qui commence au même endroit.
        # Les gardes sont des règles d'identité, jamais des modifications.
        active = tuple(rules)
        protected = document.get("_protected")
        if protected is None:
            protected = linguistic_forms(document, False)
        for old, new, proper in protected:
            key = old.casefold()
            if key in rules:
                if rules[key][1:] != (new, proper):
                    raise ValueError(f"Règle en conflit entre les modes : {old}")
                continue
            if any(key.startswith(prefix) and len(key) > len(prefix)
                   and not re.match(r"\w", key[len(prefix)]) for prefix in active):
                rules[key] = (old, old, False)
    if not rules:
        raise ValueError("Glossaire vide")
    # Longer expressions take precedence. Match across ordinary spaces/newlines,
    # but keep original separators when the replacement has the same word count.
    def pattern(old):
        separator = r"[ \n]+" if re.search(COLOR_CONTROL, old, re.IGNORECASE) else COLOR_SEPARATOR
        exact = separator.join(re.escape(word) for word in old.split())
        if old.casefold() in case_sensitive:
            upper = separator.join(re.escape(word) for word in old.upper().split())
            return "(?-i:" + exact + "|" + upper + ")"
        return exact
    patterns = [pattern(old)
                for old, _, _ in sorted(rules.values(), key=lambda r: -len(r[0]))]
    expression = re.compile(COLOR_CONTROL + r"|(?<!\w)(?:" + "|".join(patterns) + r")(?!\w)", re.IGNORECASE)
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
                              ("expressions", "expressions"), ("vocabulary", "vocabulaire"),
                              ("syntax", "syntaxe"), ("fish", "peche"),
                              ("interface", "interface")):
        for entry in document.get(section, []):
            register(category, entry, [entry["original"],
                *(term["original"] for term in entry.get("terms", []))])
    return groups


def substitute(text, compiled, matched=None):
    rules, expression = compiled
    def replace(match):
        original = match.group()
        if re.fullmatch(COLOR_CONTROL, original, re.IGNORECASE):
            return original
        key = re.sub(r"[ \n]+", " ", original).casefold()
        explicit = key in rules
        if not explicit:
            key = re.sub(COLOR_SEPARATOR, " ", original, flags=re.IGNORECASE).casefold()
        old, new, proper = rules[key]
        if old == new:
            return original
        visible = re.sub(COLOR_CONTROL, "", original, flags=re.IGNORECASE)
        if visible.isupper():
            new = new.upper()
        elif not proper:
            new = new[:1].upper() + new[1:] if visible[0].isupper() else new[:1].lower() + new[1:]
        separator = r"[ \n]+" if explicit else COLOR_SEPARATOR
        separators = re.findall(separator, original, flags=re.IGNORECASE)
        words = new.split()
        if len(words) >= len(separators) + 1:
            new = words[0] + "".join(sep + word for sep, word in zip(separators, words[1:]))
            remaining = words[len(separators) + 1:]
            if remaining:
                new += " " + " ".join(remaining)
        elif "\n" in original or (not explicit and re.search(COLOR_CONTROL, original, re.IGNORECASE)):
            # Never discard a line break or an implicit color boundary.
            return original
        # Explicit colored variants may move a color boundary to the intended
        # word, but must preserve the original sequence of control bytes.
        before = re.findall(CONTROL, original, re.IGNORECASE)
        after = re.findall(CONTROL, new, re.IGNORECASE)
        if [c.casefold() for c in before] != [c.casefold() for c in after]:
            return original
        if original.count("\n") != new.count("\n"):
            return original
        # Preserve the spelling of the original tokens, even in uppercase text.
        tokens = iter(before)
        new = re.sub(CONTROL, lambda _: next(tokens), new, flags=re.IGNORECASE)
        if matched is not None and new != original:
            matched.append((key, original, new))
        return new
    # Color controls are transparent only inside a word separator or an explicit
    # colored variant. Standalone controls are matched and returned unchanged.
    chunks = re.split("(" + HARD_CONTROL + ")", text, flags=re.IGNORECASE)
    return "".join(chunk if i % 2 else expression.sub(replace, chunk)
                   for i, chunk in enumerate(chunks))

def load_interface_scope(path=None):
    path = INTERFACE_SCOPE if path is None else Path(path)
    if not path.exists():
        return {}
    scope = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(scope, dict):
        raise ValueError("Liste d'interface invalide")
    for name, record in scope.items():
        if (not isinstance(record, dict)
                or not isinstance(record.get("sha256"), str)
                or not re.fullmatch(r"[0-9a-f]{64}", record["sha256"])
                or not isinstance(record.get("indices"), list)
                or any(type(i) is not int or i < 0 for i in record["indices"])):
            raise ValueError(f"Liste d'interface invalide : {name}")
    return scope


def approved_interface_indices(scope, name, data, parsed):
    record = scope.get(name)
    if record is None:
        return set()
    if record["sha256"] != hashlib.sha256(data).hexdigest():
        raise ValueError(f"Version BMG différente pour l'interface : {name}")
    indices = set(record["indices"])
    valid = {message["index"] for message in parsed["messages"]}
    if not indices <= valid:
        raise ValueError(f"Index d'interface invalide : {name}")
    return indices


def interface_candidates(parsed, normal, interface):
    """Comparer les deux modes sur le texte original, sans autoriser de message."""
    for message in parsed["messages"]:
        original = message["text"]
        general = substitute(original, normal)
        revised = substitute(original, interface)
        if general != revised:
            yield message, revised


def generate(entries, source, *, document=None, include_matches=False, interface_scope=None):
    if document is None:
        document = load_glossary()
    compiled = compile_rules(document)
    interface = None
    scope = {}
    if document.get("interface"):
        interface = compile_rules(document, include_interface=True)
        scope = load_interface_scope() if interface_scope is None else interface_scope
    entries = list(entries)
    names = [Path(entry["entry"]).name for entry in entries]
    if any(names.count(name) != 1 for name in scope):
        raise ValueError("BMG d'interface absent ou ambigu")
    for entry in entries:
        name = Path(entry["entry"]).name
        data = source(entry)
        parsed = read_bmg(data)
        if parsed["entry_size"] != 20:
            if name in scope:
                raise ValueError(f"BMG d\'interface non modifiable : {name}")
            continue
        approved = approved_interface_indices(scope, name, data, parsed)
        changes = {}
        for message in parsed["messages"]:
            old = message["text"]
            matched = [] if include_matches else None
            active = interface if message["index"] in approved else compiled
            new = substitute(old, active, matched)
            if new != old:
                changes[message["index"]] = (old, new, matched) if include_matches else (old, new)
        if changes:
            yield name, data, changes
