"""Regressions reproduites pendant le premier essai en jeu."""
import unittest

from glossary import compile_rules, load_glossary, substitute


class Alpha2RegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        document = load_glossary()
        cls.normal = compile_rules(document)
        cls.interface = compile_rules(document, include_interface=True)

    def test_unaccented_boss_name_keeps_layout_controls(self):
        suffix = ",\n{1a07ff00010052}titre{1a07000004005a}"
        self.assertEqual(substitute("DIONEA" + suffix, self.normal),
                         "MAUDITE HERBE À POUX" + suffix)
        self.assertEqual(substitute("Dionéa", self.normal), "Maudite Herbe à poux")
        self.assertEqual(substitute("Dioneart", self.normal), "Dioneart")

    def test_insect_determiner_agrees_across_observed_separators(self):
        cases = {
            "Cet insecte doré": "Cette bebitte en or",
            "Cet insecte\ndoré": "Cette bebitte\nen or",
            "Cet {1a06ff000001}insecte doré{1a06ff000000}":
                "Cette {1a06ff000001}bebitte en or{1a06ff000000}",
        }
        for original, expected in cases.items():
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.normal), expected)

    def test_unaccented_menu_is_still_scoped_to_interface(self):
        self.assertEqual(substitute("Ecran de quête", self.normal), "Ecran de quête")
        self.assertEqual(substitute("Ecran de quête", self.interface), "Aventure")
        self.assertEqual(substitute("Voulez-vous sauvegarder?", self.normal),
                         "Voulez-vous sauvegarder?")
        self.assertEqual(substitute("Voulez-vous sauvegarder?", self.interface),
                         "Tu veux-tu sauvegarder?")


if __name__ == "__main__":
    unittest.main()
