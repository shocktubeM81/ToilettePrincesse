import unittest

from glossary import compile_rules, contextual_document, load_glossary, rule_groups, substitute


class SyntaxTests(unittest.TestCase):
    def setUp(self):
        self.document = load_glossary()
        self.automatic = compile_rules(self.document)
        self.contextual = compile_rules(contextual_document(self.document))

    def test_all_syntax_forms(self):
        for entry in self.document["syntax"]:
            for form in (entry, *entry.get("terms", [])):
                original, localized = form["original"], form["localized"]
                with self.subTest(original=original):
                    compiled = self.automatic if entry["automatic"] else self.contextual
                    other = self.contextual if entry["automatic"] else self.automatic
                    self.assertEqual(substitute(original, compiled), localized)
                    self.assertEqual(substitute(original, other), original)

    def test_longer_expressions_take_precedence(self):
        cases = {
            "Tu as raison.": "T'as raison.",
            "Je suis désolée.": "J'suis désolée.",
            "Ce n’est pas grave.": "C'est pas grave.",
            "Tu as du mal.": "Tu as du mal.",
        }
        for original, expected in cases.items():
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.automatic), expected)
        self.assertEqual(substitute("Tu as du mal.", self.contextual), "Tu as de la misère.")
        self.assertEqual(substitute("Je suis désolé.", self.contextual), "Je suis désolé.")
        self.assertEqual(substitute("JE SUIS DÉSOLÉE.", self.contextual), "JE SUIS DÉSOLÉE.")

    def test_guard_does_not_record_a_change(self):
        matches = []
        original = "Tu as du mal."
        self.assertEqual(substitute(original, self.automatic, matches), original)
        self.assertEqual(matches, [])

    def test_conflicting_rule_rejected(self):
        document = {"places": [], "syntax": [
            {"original": "Tu as", "localized": "T'as", "automatic": True},
            {"original": "Tu as", "localized": "Tu possèdes", "automatic": False},
        ]}
        with self.assertRaises(ValueError):
            compile_rules(document)

    def test_ambiguities_and_no_cascade(self):
        for original in ("Je suis la piste.", "Celui-ci et celui-là.", "Le car arrive."):
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.automatic), original)
        self.assertEqual(substitute("Celui-ci et celui-là.", self.contextual), "Celui-là et celui-là.")

    def test_controls_and_line_breaks(self):
        self.assertEqual(substitute("{1a05000001}TU ES{1a05000002}", self.automatic),
                         "{1a05000001}T'ES{1a05000002}")
        self.assertEqual(substitute("Tu\nas", self.automatic), "Tu\nas")
        self.assertEqual(substitute("Tu{1a05000001} as", self.automatic), "Tu{1a05000001} as")

    def test_report_group(self):
        self.assertIn(("syntaxe", "Ah bon ?", "Ah ouin?"),
                      rule_groups(contextual_document(self.document))["ah bon?"])


if __name__ == "__main__":
    unittest.main()
