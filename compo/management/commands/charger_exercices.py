from django.core.management.base import BaseCommand
from django.db import transaction

from compo.banque_sequentielle import BANQUE as SEQUENTIELLE
from compo.models import Composition, Exercice, TestCache, Theme

F, M, D = "F", "M", "D"
BAREME = {F: 4, M: 6, D: 10}


def t(entrees, sortie):
    """Les valeurs séparées par des espaces deviennent une valeur par ligne."""
    return entrees.replace(" ", "\n"), sortie.replace(" ", "\n")


ANCIENNE = [
    ("Somme de deux nombres", F, "Écrire un algorithme qui lit deux entiers, calcule leur somme et l'affiche.",
     t("3 5", "8"), [t("10 20", "30"), t("-4 9", "5"), t("0 0", "0")]),
    ("Parité d'un nombre", F, "Lire un entier n positif ou nul. Afficher pair s'il est pair, sinon impair (en minuscules).",
     t("8", "pair"), [t("0", "pair"), t("4", "pair"), t("7", "impair"), t("15", "impair")]),
    ("Maximum de deux nombres", F, "Lire deux entiers et afficher le plus grand des deux.",
     t("6 2", "6"), [t("3 9", "9"), t("9 3", "9"), t("-2 -5", "-2"), t("4 4", "4")]),
    ("Aire d'un rectangle", F, "Lire la longueur puis la largeur (entiers) d'un rectangle et afficher son aire.",
     t("3 6", "18"), [t("4 5", "20"), t("1 1", "1"), t("12 3", "36"), t("0 7", "0")]),
    ("Factorielle", M, "Lire un entier n positif ou nul, calculer n! (produit des entiers de 1 à n, avec 0! = 1) et l'afficher.",
     t("5", "120"), [t("0", "1"), t("1", "1"), t("6", "720"), t("10", "3628800")]),
    ("Somme des chiffres", M, "Lire un entier n positif ou nul et afficher la somme de ses chiffres (utiliser div et mod).",
     t("245", "11"), [t("123", "6"), t("0", "0"), t("9999", "36"), t("1000", "1")]),
    ("PGCD de deux nombres", M, "Lire deux entiers strictement positifs et afficher leur plus grand commun diviseur.",
     t("8 12", "4"), [t("12 18", "6"), t("17 5", "1"), t("100 75", "25"), t("7 7", "7")]),
    ("Nombre de diviseurs", M, "Lire un entier n strictement positif et afficher son nombre de diviseurs (1 et n compris).",
     t("10", "4"), [t("12", "6"), t("1", "1"), t("13", "2"), t("36", "9")]),
    ("Nombres premiers jusqu'à N",  D, "Écrire une fonction EstPremier(n) qui renvoie vrai si n est premier. L'utiliser pour lire un entier N et afficher, un par ligne, les nombres premiers inférieurs ou égaux à N.",
     t("10", "2 3 5 7"), [t("2", "2"), t("13", "2 3 5 7 11 13"), t("30", "2 3 5 7 11 13 17 19 23 29")]),
    ("Nombres parfaits jusqu'à N", D, "Un nombre parfait est égal à la somme de ses diviseurs propres (sans lui-même) : 6 = 1 + 2 + 3. Écrire une fonction EstParfait(n), puis lire N et afficher, un par ligne, les nombres parfaits inférieurs ou égaux à N.",
     t("30", "6 28"), [t("6", "6"), t("10", "6"), t("500", "6 28 496")]),
    ("Suite de Fibonacci", D, "Lire un entier n supérieur ou égal à 1 et afficher, un par ligne, les n premiers termes de la suite de Fibonacci : 0, 1, 1, 2, 3, 5...",
     t("6", "0 1 1 2 3 5"), [t("1", "0"), t("5", "0 1 1 2 3"), t("8", "0 1 1 2 3 5 8 13")]),
    ("Conversion en binaire", D, "Lire un entier n strictement positif et afficher son écriture binaire sous forme d'un entier (par exemple 5 donne 101).",
     t("6", "110"), [t("5", "101"), t("1", "1"), t("10", "1010"), t("255", "11111111")]),
]


THEME_ANCIEN = {
    "Somme de deux nombres": "Séquentielle", "Aire d'un rectangle": "Séquentielle",
    "Parité d'un nombre": "Conditionnelle", "Maximum de deux nombres": "Conditionnelle",
    "Factorielle": "Boucle", "Somme des chiffres": "Boucle", "PGCD de deux nombres": "Boucle",
    "Nombre de diviseurs": "Boucle", "Suite de Fibonacci": "Boucle", "Conversion en binaire": "Boucle",
    "Nombres premiers jusqu'à N": "Fonction", "Nombres parfaits jusqu'à N": "Fonction",
}
TOUT = [(THEME_ANCIEN[b[0]],) + tuple(b) for b in ANCIENNE] + [("Séquentielle",) + tuple(b) for b in SEQUENTIELLE]


class Command(BaseCommand):
    help = "Charge la banque d'exercices par thème (tests cachés inclus). --maj remplace les exercices de même titre."

    def add_arguments(self, parser):
        parser.add_argument("--maj", action="store_true")

    @transaction.atomic
    def handle(self, *args, maj, **options):
        ajoutes = ignores = 0
        for theme_nom, titre, niveau, enonce, (entrees, sortie), tests in TOUT:
            theme, _ = Theme.objects.get_or_create(nom=theme_nom)
            exercice = Exercice.objects.filter(titre=titre).first()
            if exercice and not maj:
                ignores += 1
                continue
            champs = dict(enonce=enonce, niveau=niveau, exemple_entrees=entrees,
                          sortie_attendue=sortie, bareme=BAREME[niveau], theme=theme)
            if exercice:
                for cle, valeur in champs.items():
                    setattr(exercice, cle, valeur)
                exercice.save()
                exercice.tests.all().delete()
            else:
                exercice = Exercice.objects.create(titre=titre, **champs)
            for e, s in tests:
                TestCache.objects.create(exercice=exercice, entrees=e, sortie_attendue=s)
            ajoutes += 1
        for theme in Theme.objects.all():
            n = {niv: Exercice.objects.filter(theme=theme, niveau=niv).count() for niv in "FMD"}
            self.stdout.write(f"{theme.nom} : {n['F']} faciles, {n['M']} moyens, {n['D']} difficiles")
        self.stdout.write(f"{ajoutes} exercice(s) chargé(s), {ignores} déjà présent(s) ignoré(s).")
