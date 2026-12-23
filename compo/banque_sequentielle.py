F, M, D = "F", "M", "D"


def t(entrees, sortie):
    return entrees.replace(" ", "\n"), sortie.replace(" ", "\n")


# (titre, niveau, énoncé, (exemple entrées, exemple sortie), [tests cachés])
BANQUE = [
    ("Périmètre d'un rectangle", F, "Lire la longueur puis la largeur (entiers) d'un rectangle et afficher son périmètre.",
     t("2 8", "20"), [t("4 5", "18"), t("1 1", "4"), t("10 2", "24"), t("0 7", "14")]),
    ("Double et triple", F, "Lire un entier n. Afficher son double, puis son triple, chacun sur une ligne.",
     t("4", "8 12"), [t("0", "0 0"), t("5", "10 15"), t("-2", "-4 -6"), t("100", "200 300")]),
    ("Échange de deux variables", M, "Lire deux entiers a puis b. Échanger leurs valeurs (avec une variable temporaire) puis afficher a, puis b, chacun sur une ligne.",
     t("3 7", "7 3"), [t("1 2", "2 1"), t("-5 9", "9 -5"), t("4 4", "4 4")]),
    ("Conversion de secondes", M, "Lire un nombre de secondes s. Afficher le nombre de minutes entières, puis le nombre de secondes restantes, chacun sur une ligne.",
     t("125", "2 5"), [t("59", "0 59"), t("60", "1 0"), t("3725", "62 5"), t("0", "0 0")]),
    ("Chiffres d'un nombre à trois chiffres", M, "Lire un entier n compris entre 100 et 999. Afficher son chiffre des centaines, des dizaines, puis des unités, chacun sur une ligne.",
     t("345", "3 4 5"), [t("100", "1 0 0"), t("907", "9 0 7"), t("999", "9 9 9"), t("580", "5 8 0")]),
    ("Remise de 10 %", M, "Lire le prix d'un article (entier multiple de 10). Afficher son prix après une remise de 10 % (utiliser div).",
     t("200", "180"), [t("100", "90"), t("50", "45"), t("1000", "900"), t("30", "27")]),
    ("Heures, minutes, secondes", D, "Lire une durée en secondes (entier positif ou nul, inférieur à 86400). Afficher le nombre d'heures, de minutes puis de secondes, chacun sur une ligne.",
     t("3725", "1 2 5"), [t("0", "0 0 0"), t("59", "0 0 59"), t("3600", "1 0 0"), t("7322", "2 2 2"), t("86399", "23 59 59")]),
    ("Inverser un nombre à trois chiffres", D, "Lire un entier n compris entre 100 et 999 et afficher le nombre obtenu en inversant l'ordre de ses chiffres, sous forme d'un entier (les zéros de tête disparaissent : 120 donne 21).",
     t("234", "432"), [t("345", "543"), t("907", "709"), t("999", "999"), t("120", "21")]),
    ("Rendu de monnaie", D, "Lire un montant (entier multiple de 10). Le rendre avec le moins de pièces et billets possible parmi 500, 100, 50 et 10. Afficher, chacun sur une ligne, le nombre de billets de 500, de pièces de 100, de 50 puis de 10.",
     t("780", "1 2 1 3"), [t("500", "1 0 0 0"), t("90", "0 0 1 4"), t("1260", "2 2 1 1"), t("10", "0 0 0 1")]),
    ("Jour de la semaine", D, "Les jours sont numérotés de 0 (lundi) à 6 (dimanche). Lire le numéro j du jour actuel puis un nombre de jours n. Afficher le numéro du jour de la semaine qu'on aura n jours plus tard.",
     t("2 10", "5"), [t("0 7", "0"), t("6 1", "0"), t("3 100", "5"), t("5 20", "4")]),
    ("Durée entre deux heures", D, "Lire une heure de début (heures puis minutes) et une heure de fin (heures puis minutes) du même jour, la fin étant après le début. Afficher la durée écoulée : d'abord les heures, puis les minutes, chacun sur une ligne.",
     t("8 30 11 15", "2 45"), [t("9 0 10 0", "1 0"), t("13 45 14 10", "0 25"), t("0 0 23 59", "23 59"), t("7 50 12 5", "4 15")]),
]
