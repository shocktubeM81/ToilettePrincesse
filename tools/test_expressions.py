import unittest

from glossary import compile_rules, contextual_document, load_glossary, rule_groups, substitute


class ExpressionTests(unittest.TestCase):
    def setUp(self):
        self.document = load_glossary()
        self.automatic = compile_rules(self.document)
        self.contextual = compile_rules(contextual_document(self.document))

    def test_all_expressions_and_variants(self):
        for entry in self.document["expressions"]:
            for form in [entry, *entry.get("terms", [])]:
                original, localized = form["original"], form["localized"]
                with self.subTest(original=original):
                    if entry["automatic"]:
                        self.assertEqual(substitute(original, self.automatic), localized)
                        self.assertEqual(substitute(original, self.contextual), original)
                    else:
                        self.assertEqual(substitute(original, self.automatic), original)
                        self.assertEqual(substitute(original, self.contextual), localized)

    def test_context_does_not_change_names(self):
        self.assertEqual(substitute("Toal : Viens ici", self.contextual), "Toal : Viens icitte")
        self.assertEqual(substitute("Toal : Viens ici", self.automatic), "St-Lin : Viens ici")

    def test_case_and_control_codes(self):
        self.assertEqual(substitute("DÉPÊCHE-TOI", self.automatic), "GROUILLE-TOI")
        self.assertEqual(substitute("{1a05000001}Je ne sais pas{1a05000002}", self.automatic),
                         "{1a05000001}Je sais pas{1a05000002}")

    def test_line_breaks(self):
        self.assertEqual(substitute("Je ne\nsais pas", self.automatic), "Je ne\nsais pas")
        self.assertEqual(substitute("Tout à\nl'heure", self.contextual), "Tout à\nl'heure")

    def test_new_automatic_expressions(self):
        cases = {
            "Tu as raison.": "T'as raison.",
            "Je suis désolée!": "J'suis désolée!",
            "Je suis désolé.": "J'suis désolé.",
            "Ne t’inquiète pas.": "Inquiète-toi pas.",
            "TU AS RAISON": "T'AS RAISON",
            "Je suis désolé de partir.": "J'suis désolé de partir.",
        }
        for original, expected in cases.items():
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.automatic), expected)
                self.assertEqual(substitute(original, self.contextual), original)

    def test_new_contextual_expressions(self):
        cases = {
            "Pas du tout!": "Pantoute!",
            "J’ai du mal à avancer.": "J'ai de la misère à avancer.",
            "C’est dommage.": "C'est de valeur.",
            "Ça m’énerve!": "Ça m'énarve!",
            "Quoi de neuf?": "Quoi de bon?",
            "Ça alors!": "Ben voyons!",
            "Maintenant, viens.": "À c't'heure, viens.",
        }
        for original, expected in cases.items():
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.automatic), original)
                self.assertEqual(substitute(original, self.contextual), expected)

    def test_ambiguous_expressions_are_not_automatic(self):
        for original in ("Il y en a pas mal.", "Laisse tomber la pierre.",
                         "Il arrive tout de suite après moi.", "Peut-être viendra-t-il."):
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.automatic), original)

    def test_report_group(self):
        groups = rule_groups(contextual_document(self.document))
        self.assertIn(("expressions", "Tout à l'heure", "Tantôt"), groups["tout à l’heure"])


if __name__ == "__main__":
    unittest.main()
