"""Remplacements terminologiques locaux, sans publier les dialogues sources."""
import json
import re
from pathlib import Path

from bmg import read_bmg

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "glossary" / "places.json"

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

def substitute(text, compiled):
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
        return new
    # Never substitute inside encoded control tokens.
    chunks = re.split(r"(\{1a[0-9a-fA-F]*\}|\{byte:[0-9a-fA-F]{2}\})", text)
    return "".join(chunk if i % 2 else expression.sub(replace, chunk)
                   for i, chunk in enumerate(chunks))

def generate(entries, source):
    compiled = compile_rules(json.loads(GLOSSARY.read_text(encoding="utf-8")))
    for entry in entries:
        name = Path(entry["entry"]).name
        data = source(entry)
        parsed = read_bmg(data)
        if parsed["entry_size"] != 20:
            continue
        changes = {}
        for message in parsed["messages"]:
            old = message["text"]
            new = substitute(old, compiled)
            if new != old:
                changes[message["index"]] = (old, new)
        if changes:
            yield name, data, changes
