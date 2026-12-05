import unittest

from glossary import compile_rules, load_glossary, rule_groups, substitute


class FishingTests(unittest.TestCase):
    def setUp(self):
        self.document = load_glossary()
        self.rules = compile_rules(self.document)

    def test_all_fishing_forms(self):
        for entry in self.document["fish"]:
            for form in (entry, *entry.get("terms", [])):
                with self.subTest(original=form["original"]):
                    self.assertEqual(substitute(form["original"], self.rules), form["localized"])

    def test_fishing_and_existing_names(self):
        cases = {
            "Goujon": "Méné",
            "des goujons": "des ménés",
            "Silure de Toal": "Barbotte de St-Lin",
            "un silure de Toal": "une barbotte de St-Lin",
            "du silure de Toal": "de la barbotte de St-Lin",
            "Truite fétide": "Truite puante",
            "Brochet d’Hylia": "Brochet du lac St-Jean",
            "une perche d'Hyrule": "un achigan du Kébec",
            "la perche d’Hyrule": "l'achigan du Kébec",
            "cette perche d'Hyrule": "cet achigan du Kébec",
            "les perches d'Hyrule": "les achigans du Kébec",
            "Loche d'Hyrule": "Lotte du Kébec",
            "Carnet de pêche": "Journal de pêche",
            "Lombric": "Ver de terre",
            "une larve d’abeille": "un ver blanc",
            "les larves d'abeille": "les vers blancs",
            "Flotteur": "Bouchon",
            "un leurre tournoyant": "une cuillère",
            "des leurres coulants": "des leurres plombés",
            "Barque": "Chaloupe",
            "Pêche au coup": "Pêche au bouchon",
            "du fil de pêche": "de la ligne à pêche",
            "des fils de pêche": "des lignes à pêche",
            "Canne à pêche": "Canne à pêche",
            "Ver de terre": "Ver de terre",
            "Toal": "St-Lin",
            "Hyrule": "Kébec",
            "Potiron toalien": "Citrouille linoise",
            "{1a05000001}GOUJON{1a05000002}": "{1a05000001}MÉNÉ{1a05000002}",
        }
        for original, expected in cases.items():
            with self.subTest(original=original):
                self.assertEqual(substitute(original, self.rules), expected)

    def test_unique_ownership(self):
        groups = rule_groups(self.document)
        self.assertEqual(groups["silure de toal"], {("peche", "Silure de Toal", "Barbotte de St-Lin")})
        self.assertEqual(groups["larve d'abeille"], {("peche", "Larve d'abeille", "Ver blanc")})


if __name__ == "__main__":
    unittest.main()
