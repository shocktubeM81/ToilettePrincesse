import json
import tempfile
import unittest
from pathlib import Path
from glossary import GLOSSARY_DIR, GLOSSARY_SECTIONS, compile_rules, load_glossary, rule_groups, substitute

class GlossaryTests(unittest.TestCase):
    def setUp(self):
        self.rules = compile_rules(load_glossary())

    def test_place(self):
        self.assertEqual(substitute("Toal et Toalien", self.rules), "St-Lin et Linois")
        self.assertEqual(substitute("TOAL, toaliennes", self.rules), "ST-LIN, linoises")
        self.assertEqual(substitute("Antitoal", self.rules), "Antitoal")

    def test_terms(self):
        self.assertEqual(substitute("potiron\ntoalien", self.rules), "citrouille\nlinoise")
        self.assertEqual(substitute("Fromage toalien", self.rules), "Fromage linois")

    def test_control_codes(self):
        self.assertEqual(substitute("{1a05000001}Toal{1a05000002}", self.rules), "{1a05000001}St-Lin{1a05000002}")

    def test_kebec_context(self):
        cases = {
            "Hyrule": "Kébec",
            "Château d'Hyrule": "Château Frontenac",
            "le château\nd'Hyrule": "le château\nFrontenac",
            "Citadelle d’Hyrule": "Citadelle de Kébec",
            "royaume d'Hyrule": "royaume du Kébec",
            "Famille royale d'Hyrule": "Famille royale du Kébec",
            "plaine d'Hyrule": "plaine du Kébec",
            "en Hyrule": "au Kébec",
            "à Hyrule": "à Kébec",
            "les Hyruliens et les Hyruliennes": "les Kébécois et les Kébécoises",
            "Hyrule et Toal": "Kébec et St-Lin",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_valdor_rochons(self):
        cases = {
            "Village Cocorico": "Village Val-d'Or",
            "les Gorons de Cocorico": "les Rochons de Val-d'Or",
            "un Goron": "un Rochon",
            "un guerrier goron": "un guerrier rochon",
            "GORONS": "ROCHONS",
            "Antigoron": "Antigoron",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_mont_chaudron(self):
        cases = {
            "Montagne de la Mort": "Mont Chaudron",
            "la montagne de la Mort": "le mont Chaudron",
            "au pied de la montagne de la Mort": "au pied du mont Chaudron",
            "aller à la montagne de la Mort": "aller au mont Chaudron",
            "sur la montagne de la Mort": "sur le mont Chaudron",
            "MONTAGNE DE LA MORT": "MONT CHAUDRON",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_crapets(self):
        cases = {
            "un Zora": "un Crapet",
            "les Zoras": "les Crapets",
            "Domaine Zora": "Domaine des Crapets",
            "rivière Zora": "rivière des Crapets",
            "Armure Zora": "Armure de Crapet",
            "les Gorons et les Zoras": "les Rochons et les Crapets",
            "ZORAS": "CRAPETS",
            "Zorano": "Zorano",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_lac_st_jean(self):
        cases = {
            "Lac Hylia": "Lac St-Jean",
            "lac Hylia": "Lac St-Jean",
            "Lac\nHylia": "Lac\nSt-Jean",
            "LAC HYLIA": "LAC ST-JEAN",
            "Hylia": "Hylia",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_provinces(self):
        cases = {
            "Latouane": "Lanaudière",
            "Firone": "Laurentides",
            "Ordinn": "Abitibi",
            "Lanelle": "Saguenay",
            "Toal, en Latouane": "St-Lin, dans Lanaudière",
            "Forêt de Firone": "Forêt des Laurentides",
            "en Firone": "dans les Laurentides",
            "en\nFirone": "dans\nles Laurentides",
            "Province d'Ordinn": "Province de l'Abitibi",
            "en Ordinn": "en Abitibi",
            "Province de Lanelle": "Province du Saguenay",
            "en Lanelle": "au Saguenay",
            "LAC HYLIA": "LAC ST-JEAN",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_tadoussac(self):
        cases = {
            "Désert Gerudo": "Dunes de Tadoussac",
            "dans le désert Gerudo": "dans les dunes de Tadoussac",
            "du désert de Gerudo": "des dunes de Tadoussac",
            "au désert Gerudo": "aux dunes de Tadoussac",
            "Désert\nGerudo": "Dunes\nde Tadoussac",
            "Gorge Gerudo": "Fjord de Tadoussac",
            "dans la gorge Gerudo": "dans le fjord de Tadoussac",
            "de la gorge Gerudo": "du fjord de Tadoussac",
            "à la gorge de Gerudo": "au fjord de Tadoussac",
            "Gerudo": "Gerudo",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_appalaches(self):
        cases = {
            "Pics Blancs": "Appalaches",
            "dans les Pics Blancs": "dans les Appalaches",
            "aux Pics Blancs": "aux Appalaches",
            "Sommet des Pics Blancs": "Sommet des Appalaches",
            "Ruines des Pics Blancs": "Chalet des Appalaches",
            "aux ruines des Pics Blancs": "au Chalet des Appalaches",
            "dans les ruines des Pics Blancs": "dans le Chalet des Appalaches",
            "Montagnes des Pics Blancs": "Montagnes appalachiennes",
            "PICS BLANCS": "APPALACHES",
            "Tour du Jugement": "Prison de Bordeaux",
            "Mine Goron": "Mine Noranda",
            "Mines Goron": "Mine Noranda",
            "aux mines Goron": "à la Mine Noranda",
            "Palais du Crépuscule": "Palais de l'Autre Bord",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_val_jalbert(self):
        cases = {
            "Village oublié": "Val-Jalbert",
            "le village oublié": "Val-Jalbert",
            "du village oublié": "de Val-Jalbert",
            "au village oublié": "à Val-Jalbert",
            "dans le village oublié": "à Val-Jalbert",
            "vers le village oublié": "vers Val-Jalbert",
            "VILLAGE OUBLIÉ": "VAL-JALBERT",
            "Tour du Jugement": "Prison de Bordeaux",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_sept_iles(self):
        cases = {
            "Célestia": "Sept-Îles",
            "à Célestia": "à Sept-Îles",
            "de Célestia": "de Sept-Îles",
            "en Célestia": "à Sept-Îles",
            "CÉLESTIA": "SEPT-ÎLES",
            "Célestiens": "P'tits poulets",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_ptits_poulets(self):
        cases = {
            "un Célestien": "un P'tit poulet",
            "les Célestiens": "les P'tits poulets",
            "une Célestienne": "une P'tite poulette",
            "les Célestiennes": "les P'tites poulettes",
            "célestiens": "p'tits poulets",
            "CÉLESTIENS": "P'TITS POULETS",
            "Célestia": "Sept-Îles",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_feux_follets(self):
        cases = {
            "un Twili": "un Feu follet",
            "les Twilis": "les Feux follets",
            "twilis": "feux follets",
            "TWILIS": "FEUX FOLLETS",
            "Royaume du Crépuscule": "L'Autre Bord",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_autre_bord(self):
        cases = {
            "Royaume du Crépuscule": "L'Autre Bord",
            "le royaume du Crépuscule": "L'Autre Bord",
            "princesse du royaume du Crépuscule": "princesse de l'Autre Bord",
            "aller au royaume du Crépuscule": "aller de l'Autre Bord",
            "vivre dans le monde du Crépuscule": "vivre de l'Autre Bord",
            "vers le royaume du Crépuscule": "vers l'Autre Bord",
            "Monde du Crépuscule": "L'Autre Bord",
            "ROYAUME DU CRÉPUSCULE": "L'AUTRE BORD",
            "au crépuscule": "au crépuscule",
            "les Twilis": "les Feux follets",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_characters(self):
        for character in load_glossary()["characters"]:
            if character["automatic"]:
                with self.subTest(name=character["original"]):
                    self.assertEqual(substitute(character["original"], self.rules), character["localized"])
        cases = {
            "Midona et Moï": "Mélina et Roussel",
            "Maire Bohdan": "Bob le maire",
            "le maire Bohdan": "Bob le maire",
            "Princesse Machaon": "Princesse Agathe",
            "Dr. Borville": "Dr. Boisvert",
            "Matornia": "Yvette",
            "une prune, un yéti, un ami loyal": "une prune, un yéti, un ami loyal",
            "que je lise": "que je lise",
            "un papillon Machaon": "un papillon Machaon",
            "Baba et Baba Junior": "Coucou et Ti-Coucou",
            "Baba": "Coucou",
            "BABA": "COUCOU",
            "un baba": "un baba",
            "Louise": "Louise",
            "Gor Granit": "Roch Aumont",
            "Gor Cobalt": "Roch Lamothe",
            "Gor Syéni": "Roch Émile",
            "Gor Liggs": "Roch Lépine",
            "Morrock": "Roch Hercules",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_new_character_names(self):
        cases = {
            "Colin et Anaïs": "Ti-Co et Béatrice",
            "Tobi et Ash": "Roger et Audrey",
            "Giovanni et Impa": "Jean-Guy et Bernadette",
            "Trille et Pirolo": "Ti-Pit et Ti-Paul",
            "Baba Junior": "Ti-Coucou",
            "Fils de Baba": "Ti-Coucou",
            "Baba Jr.": "Ti-Coucou",
            "un baba, un colin, un trille": "un baba, un colin, un trille",
            "COLIN": "TI-CO",
            "Link et Epona": "Link et Epona",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_ginette_gagnon(self):
        cases = {
            "Madame Irimpa": "Madame Ginette",
            "Irimpa": "Ginette",
            "Ganon et Ganondorf": "Gagnon et Gagnondorf",
            "GANONDORF": "GAGNONDORF",
            "Gagnon": "Gagnon",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_traditional_names(self):
        cases = {
            "Prince Lars": "Prince Léopold",
            "Reine Luterra": "Reine Victoria",
            "Charlo et Isidore": "Honoré et Ti-Mine",
            "Morock": "Roch Hercules",
            "Morrock": "Roch Hercules",
            "Louda et Kikolou": "Délima et Séraphin",
            "Chudley": "Charles",
            "Gor Liggs": "Roch Lépine",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_enemy_names(self):
        cases = {
            "Alpha": "Face de pet",
            "Roi Bulblin": "Chef des bums",
            "Dangoross": "Roch Balboa",
            "Crapaud Mojo": "Gros Ouaouaron",
            "Faucheur": "Épée du Yable",
            "alpha et faucheur": "alpha et faucheur",
            "Dionéa": "Maudite Herbe à poux",
            "Mojo Baba": "Herbe à poux",
            "Humbaba": "Bonhomme Sept-Heures",
            "Blizzarnia": "Dame Blanche",
            "Octolacanthe": "Ashuaps",
            "Skull Kid": "Ti-Lutin",
            "Pyrodactilus": "Grand-Queue",
            "Agent du Crépuscule": "Bête noire",
            "Agents du Crépuscule": "Bêtes noires",
            "un Agent du Crépuscule": "une Bête noire",
            "cet Agent du Crépuscule": "cette Bête noire",
            "l’Agent du Crépuscule": "la Bête noire",
            "de l'Agent du Crépuscule": "de la Bête noire",
            "les Agents du Crépuscule": "les Bêtes noires",
            "le Faucheur": "l'Épée du Yable",
            "un Faucheur": "une Épée du Yable",
            "un faucheur": "un faucheur",
            "Effroi": "Croque-mort",
            "Effrois": "Croque-morts",
            "un effroi": "un effroi",
            "SKULL KID": "TI-LUTIN",
            "Golgohma": "Grosse Bebitte",
            "Aéralfos": "Couleuvre Volante",
            "Xanto spectral": "Jean-Fantôme",
            "Xanto Spectral et Xanto": "Jean-Fantôme et Jean",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_all_enemy_names(self):
        for enemy in load_glossary()["enemies"]:
            if enemy["automatic"]:
                with self.subTest(name=enemy["original"]):
                    self.assertEqual(substitute(enemy["original"], self.rules), enemy["localized"])
            for term in enemy.get("terms", []):
                with self.subTest(term=term["original"]):
                    self.assertEqual(substitute(term["original"], self.rules), term["localized"])
        self.assertEqual(substitute("un sentiment d’effroi et un spectre de fréquences", self.rules), "un sentiment d’effroi et un spectre de fréquences")
        self.assertEqual(substitute("Roi Bulblin et Bulblins", self.rules), "Chef des bums et Bums")
        self.assertEqual(substitute("Chauve-souris", self.rules), "Chauve-souris")

    def test_enemy_animal_and_armor_names(self):
        cases = {
            "Bullbo": "Cochon bleu",
            "Bullbos": "Cochons bleus",
            "un Bullbo": "un Cochon bleu",
            "les Bullbos": "les Cochons bleus",
            "Darknut": "Chevalier noir",
            "Darknuts": "Chevaliers noirs",
            "un Darknut": "un Chevalier noir",
            "les Darknuts": "les Chevaliers noirs",
            "Kargoroc": "Mouette",
            "Kargorocs": "Mouettes",
            "un Kargoroc": "une Mouette",
            "le Kargoroc": "la Mouette",
            "ce Kargoroc": "cette Mouette",
            "du Kargoroc": "de la Mouette",
            "au Kargoroc": "à la Mouette",
            "mon Kargoroc": "ma Mouette",
            "les Kargorocs": "les Mouettes",
            "tous les Kargorocs": "toutes les Mouettes",
            "Kargaroc des Ombres": "Mouette des Ombres",
            "Kargorocs des Ombres": "Mouettes des Ombres",
            "un Kargaroc des Ombres": "une Mouette des Ombres",
            "tous les Kargorocs des Ombres": "toutes les Mouettes des Ombres",
            "KARGOROC": "MOUETTE",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_dungeon_names(self):
        cases = {
            "Temple Abyssal": "Fond du lac",
            "le temple abyssal": "le fond du lac",
            "au temple abyssal": "au fond du lac",
            "dans le temple abyssal": "au fond du lac",
            "du temple abyssal": "du fond du lac",
            "Temple du Temps": "Notre-Dame-d'Antan",
            "le temple du Temps": "Notre-Dame-d'Antan",
            "du temple du Temps": "de Notre-Dame-d'Antan",
            "au temple du Temps": "à Notre-Dame-d'Antan",
            "dans le temple du Temps": "dans Notre-Dame-d'Antan",
            "à la tour du Jugement": "à la Prison de Bordeaux",
            "dans la tour du Jugement": "dans la Prison de Bordeaux",
            "Caverne de l'Ordalie": "Trou du Yable",
            "Caverne de l’Ordalie": "Trou du Yable",
            "dans la caverne de l'Ordalie": "dans le Trou du Yable",
            "à la caverne de l’Ordalie": "au Trou du Yable",
            "Sanctuaire de la Forêt": "Forêt enchantée",
            "du sanctuaire de la forêt": "de la Forêt enchantée",
            "dans le sanctuaire de la forêt": "dans la Forêt enchantée",
            "Tour du Jugement": "Prison de Bordeaux",
            "Temple Sylvestre": "Cabane dans les arbres",
            "le temple sylvestre": "la Cabane dans les arbres",
            "du temple sylvestre": "de la Cabane dans les arbres",
            "au temple sylvestre": "à la Cabane dans les arbres",
            "dans le temple sylvestre": "dans la Cabane dans les arbres",
            "Paradis du Pêcheur": "Pourvoirie du Lac Perdu",
            "au paradis du pêcheur": "à la Pourvoirie du Lac Perdu",
            "du paradis du pêcheur": "de la Pourvoirie du Lac Perdu",
            "dans le paradis du pêcheur": "dans la Pourvoirie du Lac Perdu",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_item_names(self):
        for item in load_glossary()["items"]:
            if not item.get("automatic", True) and item["original"] != item["localized"]:
                continue
            with self.subTest(name=item["original"]):
                self.assertEqual(substitute(item["original"], self.rules), item["localized"])
        cases = {
            "une épée de bois": "un bout de bois",
            "l'épée de bois": "le bout de bois",
            "à l’aérouage": "à la toupie",
            "un oeil du faucon": "une longue-vue",
            "huile à lanterne": "huile à fanal",
            "huile pour lanterne": "huile pour fanal",
            "Huile de lanterne": "Huile à fanal",
            "une lanterne": "un fanal",
            "la lanterne": "le fanal",
            "cette lanterne": "ce fanal",
            "ma lanterne": "mon fanal",
            "ta lanterne": "ton fanal",
            "sa lanterne": "son fanal",
            "de la lanterne": "du fanal",
            "à la lanterne": "au fanal",
            "lanternes": "fanaux",
            "lanterne allumée": "fanal allumé",
            "lanterne éteinte": "fanal éteint",
            "une lanterne allumée": "un fanal allumé",
            "ta lanterne éteinte": "ton fanal éteint",
            "les lanternes allumées": "les fanaux allumés",
            "Lien de l’Amitié": "Sifflet à joual",
            "Épée de Toal": "Épée de St-Lin",
            "un bout de bois": "un bout de bois",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_additional_equipment(self):
        cases = {
            "Couffin": "Berceau",
            "des couffins": "des berceaux",
            "Graines de potiron": "Graines de citrouille",
            "une graine de potiron": "une graine de citrouille",
            "un flacon plein": "une bouteille pleine",
            "ce flacon": "cette bouteille",
            "les flacons": "les bouteilles",
            "Bottes de plomb": "Bottes à cap",
            "Bottes de fer": "Bottes à cap",
            "une botte de plomb": "une botte à cap",
            "Boomerang Tornade": "Boomerang",
            "le boomerang tornade": "le boomerang",
            "Bouclier hylien": "Bouclier du Kébec",
            "des boucliers hyliens": "des boucliers du Kébec",
            "Tenue Zora": "Soute Zora",
            "tenue des Zoras": "soute Zora",
            "Zoras": "Crapets",
            "Armure Zora": "Armure de Crapet",
            "Grappin": "Crochet",
            "Double grappin": "Double crochet",
            "des doubles grappins": "des doubles crochets",
            "Boulet": "Boule",
            "un Boulet": "une Boule",
            "un boulet": "un boulet",
            "Boulet et chaîne": "Boule et chaîne",
            "Bâton Anima": "Bâton enchanté",
            "des bâtons Anima": "des bâtons enchantés",
            "Soupe de mémé": "Soupe de grand-mère",
            "la soupe de mémé": "la soupe de grand-mère",
            "Marteleur": "Gros Boulet",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_consumables_and_quest_items(self):
        cases = {
            "Rubis": "Piasse",
            "rubis vert": "piasse verte",
            "20 rubis": "20 piasses",
            "1 rubis": "1 piasse",
            "1000 rubis": "1000 piasses",
            "un rubis bleu": "une piasse bleue",
            "ce rubis violet": "cette piasse violette",
            "du rubis": "de la piasse",
            "mon rubis": "ma piasse",
            "rubis verts": "piasses vertes",
            "les rubis bleus": "les piasses bleues",
            "ces rubis orange": "ces piasses orange",
            "quelques rubis": "quelques piasses",
            "tous les rubis": "toutes les piasses",
            "UN RUBIS VERT": "UNE PIASSE VERTE",
            "un rubis\nvert": "une piasse\nverte",
            "une potion bleue": "un sirop bleu",
            "une bourse": "un porte-piasses",
            "bombes aquatiques": "torpilles",
            "insectes dorés": "bebittes en or",
            "perles de lumière": "gouttes de lumière",
            "âme de Spectre": "âme de revenant",
            "Miroir du Crépuscule": "Miroir de l'Autre Bord",
        }
        for old, expected in cases.items():
            with self.subTest(old=old):
                self.assertEqual(substitute(old, self.rules), expected)

    def test_load_categories(self):
        document = load_glossary()
        self.assertEqual(tuple(document), GLOSSARY_SECTIONS)
        for section in GLOSSARY_SECTIONS:
            with self.subTest(section=section):
                expected = json.loads((GLOSSARY_DIR / f"{section}.json").read_text(encoding="utf-8"))
                self.assertEqual(document[section], expected)
        self.assertIn("toal", rule_groups(document))

    def test_reject_invalid_category(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            for section in GLOSSARY_SECTIONS:
                (directory / f"{section}.json").write_text("[]", encoding="utf-8")
            (directory / "items.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_glossary(directory)


if __name__ == "__main__":
    unittest.main()
