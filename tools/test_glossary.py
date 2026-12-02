import json
import unittest
from glossary import GLOSSARY, compile_rules, substitute

class GlossaryTests(unittest.TestCase):
    def setUp(self):
        self.rules = compile_rules(json.loads(GLOSSARY.read_text(encoding="utf-8")))

    def test_place(self):
        self.assertEqual(substitute("Toal et Toalien", self.rules), "St-Lin et Linois")
        self.assertEqual(substitute("TOAL, toaliennes", self.rules), "ST-LIN, linoises")
        self.assertEqual(substitute("Antitoal", self.rules), "Antitoal")

    def test_terms(self):
        self.assertEqual(substitute("potiron\ntoalien", self.rules), "citrouille\nlinoise")
        self.assertEqual(substitute("Fromage toalien", self.rules), "Fromage linois")

    def test_control_codes(self):
        self.assertEqual(substitute("{1a05000001}Toal{1a05000002}", self.rules), "{1a05000001}St-Lin{1a05000002}")

if __name__ == "__main__":
    unittest.main()
