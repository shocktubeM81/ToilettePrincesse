import hashlib
import unittest
from unittest.mock import patch

from glossary import (approved_interface_indices, compile_rules, generate,
                      interface_candidates, load_glossary, rule_groups, substitute)


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.document = load_glossary()
        self.normal = compile_rules(self.document)
        self.interface = compile_rules(self.document, include_interface=True)

    def test_all_interface_forms(self):
        for entry in self.document["interface"]:
            for form in (entry, *entry.get("terms", [])):
                with self.subTest(original=form["original"]):
                    self.assertEqual(substitute(form["original"], self.interface), form["localized"])

    def test_scope_and_title(self):
        self.assertEqual(substitute("Appuyez sur START", self.normal), "Appuyez sur START")
        self.assertEqual(substitute("Appuyez sur START", self.interface), "Pèse sur START")
        self.assertEqual(substitute("Appuyez sur {1a05000010}", self.interface),
                         "Pèse sur {1a05000010}")
        self.assertEqual(substitute("Vous avez obtenu un rubis.", self.normal),
                         "Vous avez obtenu une piasse.")
        self.assertEqual(substitute("Vous avez obtenu un rubis.", self.interface),
                         "T’as obtenu une piasse.")
        self.assertEqual(substitute("Voulez-vous sauvegarder votre partie ?", self.interface),
                         "Tu veux-tu sauvegarder ta partie?")
        self.assertEqual(substitute("Carnet de pêche au coup", self.interface), "Journal de pêche")
        self.assertEqual(substitute("Appuyez sur START", self.normal), "Appuyez sur START")

    def test_colored_menu_and_partial_tutoiement(self):
        cases = {
            "Sauvegarder votre progression": "Sauvegarder ta progression",
            "à l'{1a06ff000001}écran de quête{1a06ff000000}": "au menu {1a06ff000001}Aventure{1a06ff000000}",
            "sur l'{1a06ff000001}écran de quête{1a06ff000000}": "dans le menu {1a06ff000001}Aventure{1a06ff000000}",
            "Vous avez attrapé une\n{1a06ff000001}perche d'Hyrule{1a06ff000000}!": "T'as attrapé un\n{1a06ff000001}achigan du Kébec{1a06ff000000}!",
            "Vous pouvez en pêcher quand vous\nvoulez.": "Tu peux en pêcher quand tu\nveux.",
            "Poissons que vous avez pêchés.": "Poissons que t'as pêchés.",
            "Ce\nn'est pas la peine.": "Ça\nvaut pas la peine.",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.interface), expected)
        self.assertEqual(substitute("Vous avez attrapé une\n{1a06ff000001}perche d'Hyrule{1a06ff000000}!", self.normal),
                         "Vous avez attrapé un\n{1a06ff000001}achigan du Kébec{1a06ff000000}!")

    def test_generate_requires_approval_and_matching_hash(self):
        data = b"fixture"
        parsed = {"entry_size": 20, "messages": [
            {"index": 0, "id": 100, "text": "Appuyez sur START"},
            {"index": 1, "id": 101, "text": "Appuyez sur START"},
        ]}
        entries = [{"entry": "fixture.bmg"}]
        scope = {"fixture.bmg": {"sha256": hashlib.sha256(data).hexdigest(), "indices": [0]}}
        with patch("glossary.read_bmg", return_value=parsed):
            self.assertEqual(list(generate(entries, lambda _: data, document=self.document,
                                           interface_scope={})), [])
            result = list(generate(entries, lambda _: data, document=self.document,
                                   interface_scope=scope))
            self.assertEqual(result[0][2], {0: ("Appuyez sur START", "Pèse sur START")})
            with self.assertRaises(ValueError):
                list(generate(entries, lambda _: b"wrong", document=self.document,
                              interface_scope=scope))
        self.assertEqual([m["index"] for m, _ in interface_candidates(
            parsed, self.normal, self.interface)], [0, 1])
        scope["fixture.bmg"]["indices"] = [99]
        with self.assertRaises(ValueError):
            approved_interface_indices(scope, "fixture.bmg", data, parsed)

    def test_group_and_conflict(self):
        self.assertIn(("interface", "Appuyez", "Pèse"), rule_groups(self.document)["appuyez sur start"])
        document = {"places": [], "items": [
            {"original": "Fichier", "localized": "Autre", "proper": False}
        ], "interface": [{"original": "Fichier", "localized": "Partie", "proper": False}]}
        with self.assertRaises(ValueError):
            compile_rules(document, include_interface=True)


if __name__ == "__main__":
    unittest.main()
