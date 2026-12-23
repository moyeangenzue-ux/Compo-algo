import unittest

from compo.interpreteur import executer


def run(src, *entrees):
    return executer(src, list(entrees))


class InterpreteurTests(unittest.TestCase):
    def test_somme(self):
        self.assertEqual(run("Algorithme S\nVariables a, b, s : Entier\nDébut\n lire(a)\n lire(b)\n s <- a + b\n ecrire(s)\nFin", "3", "5"), ("8\n", None))

    def test_div_mod(self):
        self.assertEqual(run("Variables s : Entier\nDébut\n lire(s)\n ecrire(s div 60)\n ecrire(s mod 60)\nFin", "3725"), ("62\n5\n", None))

    def test_fonction_premiers(self):
        src = """Algorithme Premiers
Fonction EstPremier(n : Entier) : Booleen
Variables i : Entier
Début
  Si n < 2 Alors
    retourner faux
  FinSi
  i <- 2
  TantQue i * i <= n Faire
    Si n mod i = 0 Alors
      retourner faux
    FinSi
    i <- i + 1
  FinTantQue
  retourner vrai
Fin
Variables N, k : Entier
Début
  lire(N)
  Pour k de 2 à N Faire
    Si EstPremier(k) Alors
      ecrire(k)
    FinSi
  FinPour
Fin"""
        self.assertEqual(run(src, "13"), ("2\n3\n5\n7\n11\n13\n", None))

    def test_procedure_par_reference(self):
        src = """Procédure echanger(var x, y : Entier)
Variables t : Entier
Début
  t <- x
  x <- y
  y <- t
Fin
Variables a, b : Entier
Début
  lire(a, b)
  echanger(a, b)
  ecrire(a)
  ecrire(b)
Fin"""
        self.assertEqual(run(src, "3", "7"), ("7\n3\n", None))

    def test_tableau_repeter(self):
        src = """Variables t : Tableau[1..5] de Entier
 i, s : Entier
Début
  Pour i de 1 à 5 Faire
    t[i] <- i * i
  FinPour
  s <- 0
  i <- 1
  Répéter
    s <- s + t[i]
    i <- i + 1
  Jusqu'à i > 5
  ecrire("Somme = ", s)
Fin"""
        self.assertEqual(run(src), ("Somme = 55\n", None))

    def test_erreurs(self):
        self.assertIn("division par zéro", run("Variables a : Entier\nDébut\n a <- 1 div 0\nFin")[1])
        self.assertIn("non déclarée", run("Début\n x <- 1\nFin")[1])
        self.assertIn("trop longue", run("Variables a : Entier\nDébut\n TantQue vrai Faire\n  a <- a + 1\n FinTantQue\nFin", )[1] or "")
        self.assertIn("Début", run("Variables a : Entier")[1])


if __name__ == "__main__":
    unittest.main()
