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

    def test_report_group(self):
        groups = rule_groups(contextual_document(self.document))
        self.assertIn(("expressions", "Tout à l'heure", "Tantôt"), groups["tout à l’heure"])


if __name__ == "__main__":
    unittest.main()
