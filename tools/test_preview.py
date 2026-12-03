"""Tests du rendu de prévisualisation (sans ressources du jeu)."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from patch import readable_text, write_term_reports
from glossary import compile_rules, substitute, rule_groups

class ReadablePreviewTests(unittest.TestCase):
    def test_codes_and_accents(self):
        raw = "{1a05000001}Vous retrouvez {1a06ff000001}Matante Coucou{1a06ff000000}!\n{1a07000007000a}Elle vous\ntéléporte hors du donjon."
        self.assertEqual(readable_text(raw), "Vous retrouvez Matante Coucou!\n\nElle vous téléporte hors du donjon.")

    def test_line_breaks(self):
        self.assertEqual(readable_text("un morceau\nde cœur", True), "un morceau\nde cœur")

    def test_buttons_and_literals(self):
        self.assertEqual(readable_text("Appuyez sur {1a05000010} ou {1a0500000f}."), "Appuyez sur [bouton] ou [bouton].")
        self.assertEqual(readable_text("{{texte}}"), "{texte}")

    def test_grouped_reports(self):
        document = {"places": [], "items": [
            {"original": "Bourse", "localized": "Porte-piasses", "proper": False,
             "terms": [{"original": "une bourse", "localized": "un porte-piasses"}]},
            {"original": "Rubis", "localized": "Piastre", "proper": False}
        ]}
        old = "Vous trouvez une bourse et un rubis."
        matched = []
        new = substitute(old, compile_rules(document), matched)
        self.assertEqual(new, "Vous trouvez un porte-piasses et un piastre.")
        self.assertEqual(len(matched), 2)
        self.assertEqual(rule_groups(document)["une bourse"], {("objets", "Bourse", "Porte-piasses")})
        messages = [("test.bmg", b"", {1: (old, new, matched)})]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "review"
            with patch("glossary.generate", return_value=iter(messages)):
                self.assertEqual(write_term_reports(path, [], None, document), 2)
            reports = list((path / "objets").glob("*.txt"))
            self.assertEqual(len(reports), 2)
            for report in reports:
                content = report.read_text(encoding="utf-8-sig")
                self.assertIn(old, content)
                self.assertIn(new, content)
                self.assertIn("test.bmg | index=1", content)
            self.assertIn("Bourse -> Porte-piasses", (path / "INDEX.txt").read_text(encoding="utf-8-sig"))
            with self.assertRaises(ValueError):
                write_term_reports(path, [], None, document)

if __name__ == "__main__":
    unittest.main()
