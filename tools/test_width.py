import unittest

from patch import line_growth, growth_note


class WidthTests(unittest.TestCase):
    def test_longer_line(self):
        self.assertEqual(line_growth("Baba", "Coucou"), [(1, 4, 6)])
        self.assertIn("+2", growth_note("Baba", "Coucou"))

    def test_shorter_line(self):
        self.assertEqual(line_growth("Matante Coucou", "Coucou"), [])
        self.assertEqual(growth_note("Matante Coucou", "Coucou"), "")

    def test_control_codes_and_lines(self):
        old = "{1a05000001}Baba{1a05000002}\nSalut!"
        new = "{1a05000001}Coucou{1a05000002}\nSalut!"
        self.assertEqual(line_growth(old, new), [(1, 4, 6)])

    def test_layout_change(self):
        self.assertIsNone(line_growth("Salut!", "Salut!\nAllô!"))
        self.assertIn("Mise en page", growth_note("Salut!", "Salut!\nAllô!"))


if __name__ == "__main__":
    unittest.main()
