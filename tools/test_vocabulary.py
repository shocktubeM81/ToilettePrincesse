import unittest

from glossary import compile_rules, contextual_document, load_glossary, rule_groups, substitute


class VocabularyTests(unittest.TestCase):
    def setUp(self):
        self.document = load_glossary()
        self.automatic = compile_rules(self.document)
        self.contextual = compile_rules(contextual_document(self.document))

    def test_all_vocabulary_forms(self):
        for entry in self.document["vocabulary"]:
            for form in [entry, *entry.get("terms", [])]:
                original, localized = form["original"], form["localized"]
                with self.subTest(original=original):
                    compiled = self.automatic if entry["automatic"] else self.contextual
                    self.assertEqual(substitute(original, compiled), localized)
                    other = self.contextual if entry["automatic"] else self.automatic
                    self.assertEqual(substitute(original, other), original)

    def test_meals_no_cascade(self):
        original = "Petit déjeuner, déjeuner, dîner."
        self.assertEqual(substitute(original, self.automatic), original)
        self.assertEqual(substitute(original, self.contextual), "Déjeuner, dîner, souper.")

    def test_gender_plural_and_verbs(self):
        cases = {
            "une chaussure": "un soulier",
            "toutes les chaussures": "tous les souliers",
            "ce seau": "cette chaudière",
            "un insecte": "une bebitte",
            "les putois": "les moufettes",
            "des chevaux": "des jouaux",
            "elle est stupide": "elle est épaisse",
            "je m’amuse": "j'ai du fun",
            "elles se disputent": "elles se chicanent",
            "fatiguées": "brûlées",
        }
        for original, expected in cases.items():
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.contextual), expected)

    def test_automatic_and_specific_names(self):
        self.assertEqual(substitute("des pommes de terre et des moustiques", self.automatic),
                         "des patates et des maringouins")
        self.assertEqual(substitute("Potiron toalien", self.automatic), "Citrouille linoise")
        self.assertEqual(substitute("Insecte doré", self.automatic), "Bebitte en or")
        self.assertEqual(substitute("Insecte des Ombres", self.automatic), "Maringouin")
        self.assertEqual(substitute("Herbe à cheval", self.automatic), "Herbe à cheval")

    def test_control_codes_and_group(self):
        self.assertEqual(substitute("{1a05000001}PULL{1a05000002}", self.automatic),
                         "{1a05000001}CHANDAIL{1a05000002}")
        self.assertIn(("vocabulaire", "Seau", "Chaudière"),
                      rule_groups(contextual_document(self.document))["ce seau"])


if __name__ == "__main__":
    unittest.main()
