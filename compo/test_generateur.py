import unittest
from collections import Counter

from compo.generateur import exercices


class GenerateurTests(unittest.TestCase):
    def test_banque(self):
        liste = list(exercices())
        self.assertGreater(len(liste), 1000)
        n = Counter((e[0], e[2]) for e in liste)
        for theme in {e[0] for e in liste}:
            for niveau, mini in (("F", 4), ("M", 4), ("D", 8)):
                self.assertGreaterEqual(n[(theme, niveau)], mini, (theme, niveau))
        titres = [e[1] for e in liste]
        self.assertEqual(len(titres), len(set(titres)), "titres en double")
        for theme, titre, niveau, enonce, exemple, tests in liste:
            self.assertGreaterEqual(len(tests), 4, titre)
            self.assertTrue(exemple[1].strip() and all(s.strip() for _, s in tests), titre)


if __name__ == "__main__":
    unittest.main()
