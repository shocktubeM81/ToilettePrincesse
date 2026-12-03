"""Tests du rendu de prévisualisation (sans ressources du jeu)."""
import unittest
from patch import readable_text

class ReadablePreviewTests(unittest.TestCase):
    def test_codes_and_accents(self):
        raw = "{1a05000001}Vous retrouvez {1a06ff000001}Matante Coucou{1a06ff000000}!\n{1a07000007000a}Elle vous\ntéléporte hors du donjon."
        self.assertEqual(readable_text(raw), "Vous retrouvez Matante Coucou!\n\nElle vous téléporte hors du donjon.")

    def test_line_breaks(self):
        self.assertEqual(readable_text("un morceau\nde cœur", True), "un morceau\nde cœur")

    def test_buttons_and_literals(self):
        self.assertEqual(readable_text("Appuyez sur {1a05000010} ou {1a0500000f}."), "Appuyez sur [bouton] ou [bouton].")
        self.assertEqual(readable_text("{{texte}}"), "{texte}")

if __name__ == "__main__":
    unittest.main()
