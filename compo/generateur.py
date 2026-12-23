"""Génère une grande banque d'exercices. Les sorties attendues sont calculées par Python
(fonctions de référence) : elles sont donc exactes. Pur Python, sans Django."""
import itertools
import math
import random

S, C, B, I, T, FO = "Séquentielle", "Conditionnelle", "Boucle", "Itérative", "Tableau", "Fonction"
F, M, D = "F", "M", "D"
THEMES = [S, C, B, I, T, FO]
LISTE = []


def E(theme, niveau, titre, enonce, f, k=1, lo=0, hi=50, gen=None):
    """f(entrées) renvoie la liste des valeurs à afficher, une par ligne."""
    LISTE.append((theme, niveau, titre, enonce, f, gen or (lambda r: [r.randint(lo, hi) for _ in range(k)])))


# ---------- Séquentielle ----------
for a in range(2, 10):
    for b in range(1, 13):
        E(S, F, f"Calcul de {a}×n + {b}", f"Lire un entier n et afficher {a} × n + {b}.",
          lambda x, a=a, b=b: [a * x[0] + b], hi=60)
for nom, fa in [("mètres en centimètres", 100), ("heures en minutes", 60), ("jours en heures", 24),
                ("kilomètres en mètres", 1000), ("minutes en secondes", 60), ("semaines en jours", 7),
                ("euros en centimes", 100), ("kilogrammes en grammes", 1000), ("litres en millilitres", 1000),
                ("années en mois", 12), ("douzaines en unités", 12)]:
    E(S, F, f"Conversion : {nom}", f"Lire un entier (en {nom.split(' en ')[0]}) et afficher sa conversion en {nom.split(' en ')[1]} (multiplier par {fa}).",
      lambda x, fa=fa: [x[0] * fa], hi=100)
for b in range(2, 60):
    E(S, M, f"Quotient et reste par {b}", f"Lire un entier n positif ou nul. Afficher le quotient puis le reste de la division de n par {b}, chacun sur une ligne.",
      lambda x, b=b: [x[0] // b, x[0] % b], hi=1000)
for k in range(2, 10):
    E(S, M, f"Somme des chiffres d'un nombre à {k} chiffres", f"Lire un entier de {k} chiffres et afficher la somme de ses chiffres (sans boucle : utiliser div et mod).",
      lambda x: [sum(map(int, str(x[0])))], lo=10 ** (k - 1), hi=10 ** k - 1)
for c in itertools.combinations([500, 200, 100, 50, 20, 10, 5, 2, 1], 3):
    def f(x, c=c):
        m, sortie = x[0], []
        for v in c:
            sortie.append(m // v)
            m %= v
        return sortie
    E(S, D, f"Rendu de monnaie ({c[0]}, {c[1]}, {c[2]})",
      f"Lire un montant m (multiple de {c[2]}). Le rendre en pièces et billets de {c[0]}, {c[1]} et {c[2]}, en commençant par les plus grands (méthode gloutonne). Afficher, chacun sur une ligne, le nombre de {c[0]}, de {c[1]} puis de {c[2]}.",
      f, gen=lambda r, c=c: [r.randint(0, 60) * c[2]])

# ---------- Conditionnelle ----------
for d in range(2, 41):
    E(C, F, f"Divisibilité par {d}", f"Lire un entier n. Afficher oui si n est divisible par {d}, sinon non.",
      lambda x, d=d: ["oui" if x[0] % d == 0 else "non"],
      gen=lambda r, d=d: [r.randint(0, 40) * d if r.random() < .5 else r.randint(0, 200)])
for nom, fn in (("Maximum", max), ("Minimum", min)):
    for k in (3, 4):
        E(C, M, f"{nom} de {k} nombres", f"Lire {k} entiers et afficher {'le plus grand' if fn is max else 'le plus petit'}.",
          lambda x, fn=fn: [fn(x)], k=k, lo=-50, hi=50)
E(C, D, "Médiane de trois nombres", "Lire trois entiers et afficher celui qui est au milieu quand on les range par ordre croissant.",
  lambda x: [sorted(x)[1]], k=3)
for a1 in range(10, 17):
    for a2 in range(55, 66):
        E(C, M, f"Catégorie d'âge ({a1} ans et {a2} ans)",
          f"Lire un âge. Afficher enfant s'il est inférieur à {a1}, adulte s'il est inférieur à {a2}, sinon senior.",
          lambda x, a1=a1, a2=a2: ["enfant" if x[0] < a1 else "adulte" if x[0] < a2 else "senior"], hi=100)
for t1 in range(8, 13):
    for t2 in range(12, 15):
        for t3 in range(15, 18):
            E(C, M, f"Mention ({t1}, {t2}, {t3})",
              f"Lire une note sur 20. Afficher insuffisant si elle est inférieure à {t1}, passable si elle est inférieure à {t2}, bien si elle est inférieure à {t3}, sinon tres bien (en minuscules, sans accent).",
              lambda x, t1=t1, t2=t2, t3=t3: ["insuffisant" if x[0] < t1 else "passable" if x[0] < t2 else "bien" if x[0] < t3 else "tres bien"],
              hi=20)
for c in range(1, 31):
    E(C, F, f"Distance à {c}", f"Lire un entier n et afficher la valeur absolue de n - {c}.",
      lambda x, c=c: [abs(x[0] - c)], lo=-50, hi=80)
for p in (5, 10, 15, 20, 25, 30, 35, 40):
    for s in (50, 100, 150, 200, 500):
        E(C, M, f"Remise de {p} % dès {s}",
          f"Lire un prix entier. S'il est supérieur ou égal à {s}, appliquer {p} % de remise (prix - prix × {p} div 100), sinon ne rien changer. Afficher le prix final.",
          lambda x, p=p, s=s: [x[0] - x[0] * p // 100 if x[0] >= s else x[0]], lo=10, hi=700)
E(C, D, "Triangle : nature", "Lire les trois côtés (entiers) d'un triangle. Afficher impossible si ce n'est pas un triangle (la somme de deux côtés doit être strictement supérieure au troisième), sinon equilateral, isocele ou scalene (en minuscules, sans accent).",
  lambda x: ["impossible" if not (x[0] + x[1] > x[2] and x[0] + x[2] > x[1] and x[1] + x[2] > x[0])
             else "equilateral" if x[0] == x[1] == x[2] else "isocele" if len(set(x)) == 2 else "scalene"], k=3, lo=1, hi=10)
E(C, D, "Année bissextile", "Lire une année et afficher oui si elle est bissextile (divisible par 4 mais pas par 100, ou divisible par 400), sinon non.",
  lambda x: ["oui" if (x[0] % 4 == 0 and x[0] % 100 != 0) or x[0] % 400 == 0 else "non"],
  gen=lambda r: [r.choice([r.randint(1900, 2100), r.choice([1900, 2000, 2100, 2024, 2023, 2400, 1800])])])

# ---------- Boucle (Pour) ----------
for m in range(5, 16):
    E(B, F, f"Table de multiplication jusqu'à {m}", f"Lire un entier n. Afficher n × 1, n × 2, ..., n × {m}, un résultat par ligne.",
      lambda x, m=m: [x[0] * i for i in range(1, m + 1)], hi=30)
for k in range(2, 41):
    E(B, F, f"Les premiers multiples de {k}", f"Lire un entier n (entre 1 et 8). Afficher les n premiers multiples de {k} ({k}, {2 * k}, ...), un par ligne.",
      lambda x, k=k: [k * i for i in range(1, x[0] + 1)], lo=1, hi=8)
for p in range(1, 5):
    E(B, M, f"Somme des puissances {p}", f"Lire un entier n positif. Afficher la somme 1^{p} + 2^{p} + ... + n^{p}.",
      lambda x, p=p: [sum(i ** p for i in range(1, x[0] + 1))], lo=1, hi=15)
for k in range(2, 31):
    E(B, M, f"Compter les multiples de {k}", f"Lire un entier n positif. Afficher combien d'entiers entre 1 et n sont des multiples de {k}.",
      lambda x, k=k: [x[0] // k], lo=1, hi=200)
for k in range(2, 21):
    E(B, M, f"Somme des multiples de {k}", f"Lire un entier n positif. Afficher la somme des multiples de {k} compris entre 1 et n.",
      lambda x, k=k: [sum(range(k, x[0] + 1, k))], lo=1, hi=200)
for a in range(1, 6):
    for r_ in range(1, 7):
        E(B, M, f"Suite arithmétique ({a}, raison {r_})", f"Une suite commence à u1 = {a} et a pour raison {r_}. Lire n (entre 1 et 12) et afficher la somme de ses n premiers termes.",
          lambda x, a=a, r_=r_: [sum(a + i * r_ for i in range(x[0]))], lo=1, hi=12)
E(B, M, "Somme alternée", "Lire n positif. Afficher 1 - 2 + 3 - 4 ... jusqu'à n (le signe de n est + si n est impair).",
  lambda x: [sum((-1) ** (i + 1) * i for i in range(1, x[0] + 1))], lo=1, hi=30)
E(B, M, "Somme des diviseurs", "Lire n positif. Afficher la somme de tous ses diviseurs (1 et n compris).",
  lambda x: [sum(d for d in range(1, x[0] + 1) if x[0] % d == 0)], lo=1, hi=200)
E(B, M, "Carrés parfaits jusqu'à n", "Lire n positif. Afficher combien d'entiers k ≥ 1 vérifient k × k ≤ n.",
  lambda x: [math.isqrt(x[0])], lo=1, hi=500)
E(B, M, "Produit des impairs", "Lire n positif. Afficher le produit des entiers impairs compris entre 1 et n.",
  lambda x: [math.prod(range(1, x[0] + 1, 2))], lo=1, hi=15)

# ---------- Itérative (TantQue / Répéter) ----------
for b in range(2, 10):
    def f(x, b=b):
        n, s = x[0], 0
        while n:
            s += n % b
            n //= b
        return [s]
    E(I, D, f"Somme des chiffres en base {b}", f"Lire un entier n positif ou nul. Afficher la somme des chiffres de son écriture en base {b}.", f, hi=1000)
for t in range(1, 26):
    def f(x, t=t):
        c, a = x[0], 0
        while c < 2 * x[0]:
            c += c * t // 100
            a += 1
        return [a]
    E(I, M, f"Doubler un capital à {t} %", f"Lire un capital c0 (entier ≥ 100). Chaque année, on ajoute c × {t} div 100 au capital courant c. Afficher le nombre d'années nécessaires pour atteindre au moins 2 × c0.",
      f, lo=100, hi=1000)
for k in range(2, 21):
    def f(x, k=k):
        n, c = x[0], 0
        while n % k == 0:
            n //= k
            c += 1
        return [c]
    E(I, M, f"Divisions successives par {k}", f"Lire un entier n ≥ 1. Afficher combien de fois on peut le diviser exactement par {k} (tant que le reste est nul).",
      f, gen=lambda r, k=k: [r.choice([k ** r.randint(0, 4) * r.randint(1, 9), r.randint(1, 2000)])])
for nom, fn in (("somme", sum), ("produit", math.prod), ("maximum", max), ("nombre de valeurs", len)):
    for s in (0, -1, 99, 100, 999, -999):
        E(I, M, f"Lire jusqu'à {s} : {nom}", f"Lire des entiers jusqu'à lire la valeur {s} (qui n'est pas prise en compte). Afficher le {nom} des valeurs lues (il y en a au moins une).",
          lambda x, fn=fn: [fn(x[:-1])], gen=lambda r, s=s: [r.randint(1, 50) for _ in range(r.randint(3, 7))] + [s])
for k in range(2, 21):
    def f(x, k=k):
        m = 0
        while k ** m <= x[0]:
            m += 1
        return [m]
    E(I, M, f"Plus petite puissance de {k} supérieure à n", f"Lire un entier n ≥ 1. Afficher le plus petit entier m tel que {k}^m soit strictement supérieur à n.", f, lo=1, hi=10000)
E(I, M, "Nombre de chiffres", "Lire un entier n positif ou nul. Afficher son nombre de chiffres (0 en a un).",
  lambda x: [len(str(x[0]))], hi=99999)
E(I, D, "Inverser un nombre", "Lire un entier n positif et afficher le nombre obtenu en inversant ses chiffres (les zéros de tête disparaissent).",
  lambda x: [int(str(x[0])[::-1])], lo=1, hi=99999)
def racine(n):
    while n >= 10:
        n = sum(map(int, str(n)))
    return n
E(I, D, "Racine numérique", "Lire n positif ou nul. Répéter la somme des chiffres jusqu'à n'obtenir qu'un seul chiffre, puis l'afficher.",
  lambda x: [racine(x[0])], hi=99999)

# ---------- Tableau ----------
def tab(n, lo=0, hi=99):
    return lambda r: [r.randint(lo, hi) for _ in range(n)]


for s in range(10, 95, 5):
    E(T, M, f"Somme des éléments supérieurs à {s}", f"Lire 8 entiers dans un tableau. Afficher la somme de ceux qui sont strictement supérieurs à {s}.",
      lambda x, s=s: [sum(v for v in x if v > s)], gen=tab(8))
for d in range(2, 21):
    E(T, M, f"Éléments divisibles par {d}", f"Lire 10 entiers dans un tableau. Afficher combien d'entre eux sont divisibles par {d}.",
      lambda x, d=d: [sum(1 for v in x if v % d == 0)], gen=tab(10, 1, 60))
for nom, niv, fn in (("Somme", F, lambda x: sum(x)), ("Maximum", F, max), ("Minimum", F, min),
                     ("Nombre d'éléments pairs", M, lambda x: sum(1 for v in x if v % 2 == 0)),
                     ("Moyenne entière", M, lambda x: sum(x) // len(x))):
    for n in range(3, 13):
        E(T, niv, f"{nom} de {n} entiers", f"Lire {n} entiers dans un tableau. Afficher : {nom.lower()} (moyenne : partie entière).",
          lambda x, fn=fn: [fn(x)], gen=tab(n))
for n in range(3, 13):
    E(T, F, f"Tableau à l'envers ({n} éléments)", f"Lire {n} entiers dans un tableau puis les afficher dans l'ordre inverse, un par ligne.",
      lambda x: x[::-1], gen=tab(n))
for s in range(1, 5):
    for n in range(5, 11):
        E(T, D, f"Décalage de {s} à droite ({n} éléments)", f"Lire {n} entiers dans un tableau. Les décaler de {s} position(s) vers la droite, le dernier élément passant au début (décalage circulaire), puis afficher le tableau, un élément par ligne.",
          lambda x, s=s: x[-s:] + x[:-s], gen=tab(n))
for n in range(4, 13):
    E(T, D, f"Tri croissant de {n} entiers", f"Lire {n} entiers dans un tableau, les trier par ordre croissant puis les afficher, un par ligne.",
      lambda x: sorted(x), gen=tab(n))
for v in range(1, 13):
    E(T, M, f"Position de {v}", f"Lire 8 entiers dans un tableau. Afficher la position (à partir de 1) de la première occurrence de {v}, ou 0 s'il n'apparaît pas.",
      lambda x, v=v: [x.index(v) + 1 if v in x else 0], gen=tab(8, 1, 12))
for nom, deb in (("impairs", 0), ("pairs", 1)):
    for n in range(4, 13):
        E(T, M, f"Somme des indices {nom} ({n} éléments)", f"Lire {n} entiers dans un tableau (indices numérotés à partir de 1). Afficher la somme des éléments dont l'indice est {nom[:-1]}.",
          lambda x, deb=deb: [sum(x[deb::2])], gen=tab(n))
for n in range(4, 13):
    E(T, D, f"Deuxième plus grand de {n} entiers", f"Lire {n} entiers deux à deux distincts dans un tableau. Afficher le deuxième plus grand.",
      lambda x: [sorted(x)[-2]], gen=lambda r, n=n: r.sample(range(1, 100), n))
for n in range(4, 13):
    E(T, D, f"Valeurs distinctes parmi {n} entiers", f"Lire {n} entiers (compris entre 1 et 6) dans un tableau. Afficher combien de valeurs différentes il contient.",
      lambda x: [len(set(x))], gen=tab(n, 1, 6))

# ---------- Fonction ----------
for p in range(2, 11):
    E(FO, M, f"Puissance {p}", f"Écrire une fonction Puissance(x, n) qui renvoie x puissance n (sans opérateur de puissance). L'utiliser pour lire x (entre 0 et 9) et afficher x puissance {p}.",
      lambda x, p=p: [x[0] ** p], hi=9)
for a in range(1, 6):
    for b in (-3, -1, 2, 4):
        for c in (0, 1, 3, 5, 7):
            E(FO, M, f"Évaluer {a}x² + ({b})x + {c}", f"Écrire une fonction F(x) qui renvoie {a}×x×x + ({b})×x + {c}. Lire x et afficher F(x).",
              lambda x, a=a, b=b, c=c: [a * x[0] * x[0] + b * x[0] + c], lo=-10, hi=10)
for a in range(1, 9):
    for b in range(0, 7):
        E(FO, M, f"Procédure : suite {a}k + {b}", f"Écrire une procédure AfficherSuite(n) qui affiche, un par ligne, les n premiers termes de la suite u(k) = {a}×k + {b} (k de 1 à n). Lire n (entre 1 et 8) et l'appeler.",
          lambda x, a=a, b=b: [a * k + b for k in range(1, x[0] + 1)], lo=1, hi=8)


def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


for titre, enonce, f, lo, hi, k in [
    ("Somme récursive de 1 à n", "Écrire une fonction récursive qui renvoie 1 + 2 + ... + n. Lire n (≥ 1) et afficher le résultat.", lambda x: [x[0] * (x[0] + 1) // 2], 1, 30, 1),
    ("Factorielle récursive", "Écrire une fonction récursive Fact(n) (avec Fact(0) = 1). Lire n (entre 0 et 10) et afficher n!.", lambda x: [math.factorial(x[0])], 0, 10, 1),
    ("Fibonacci récursif", "Écrire une fonction récursive Fib(n) avec Fib(0) = 0 et Fib(1) = 1. Lire n (entre 0 et 12) et afficher Fib(n).", lambda x: [fib(x[0])], 0, 12, 1),
    ("Puissance de 2 récursive", "Écrire une fonction récursive qui renvoie 2 puissance n. Lire n (entre 0 et 20) et afficher le résultat.", lambda x: [2 ** x[0]], 0, 20, 1),
    ("PGCD récursif", "Écrire une fonction récursive Pgcd(a, b) (algorithme d'Euclide). Lire a et b (entiers ≥ 1) et afficher leur PGCD.", lambda x: [math.gcd(*x)], 1, 200, 2),
    ("Nombre de chiffres récursif", "Écrire une fonction récursive qui renvoie le nombre de chiffres d'un entier positif ou nul (0 a un chiffre). Lire n et afficher le résultat.", lambda x: [len(str(x[0]))], 0, 99999, 1),
    ("Somme des chiffres récursive", "Écrire une fonction récursive qui renvoie la somme des chiffres d'un entier positif ou nul. Lire n et afficher le résultat.", lambda x: [sum(map(int, str(x[0])))], 0, 99999, 1),
]:
    E(FO, D, titre, enonce, f, k=k, lo=lo, hi=hi)
for k in range(2, 41):
    E(FO, M, f"Multiples de {k} avec une fonction", f"Écrire une fonction EstMultiple(n) qui renvoie vrai si n est un multiple de {k}. Lire N (entre {k} et 60) et afficher, un par ligne, les multiples de {k} compris entre 1 et N, en utilisant cette fonction.",
      lambda x, k=k: list(range(k, x[0] + 1, k)), gen=lambda r, k=k: [r.randint(k, max(k, 60))])


# ---------- Compléments : niveaux manquants ----------
for k in range(2, 21):
    E(B, D, f"Couples dont la somme est multiple de {k}", f"Lire n (entre 2 et 30). Afficher combien de couples (i, j) vérifient 1 ≤ i < j ≤ n et i + j multiple de {k} (deux boucles Pour imbriquées).",
      lambda x, k=k: [sum(1 for i in range(1, x[0] + 1) for j in range(i + 1, x[0] + 1) if (i + j) % k == 0)], lo=2, hi=30)
for k in range(1, 11):
    E(B, D, f"Somme double ×{k}", f"Lire n (entre 1 et 15). Afficher la somme, pour i de 1 à n et j de 1 à i, de j × {k}.",
      lambda x, k=k: [sum(j * k for i in range(1, x[0] + 1) for j in range(1, i + 1))], lo=1, hi=15)
E(B, D, "Triplets pythagoriciens", "Lire n (entre 5 et 40). Afficher combien de triplets (a, b, c) vérifient 1 ≤ a < b < c ≤ n et a² + b² = c².",
  lambda x: [sum(1 for a in range(1, x[0] + 1) for b in range(a + 1, x[0] + 1) for c in range(b + 1, x[0] + 1) if a * a + b * b == c * c)], lo=5, hi=40)
for s1 in (100, 200, 300, 400):
    for t1, t2 in ((5, 10), (10, 20), (10, 25), (15, 30), (20, 40)):
        E(C, D, f"Impôt progressif ({s1}, {t1} %, {t2} %)",
          f"Lire un revenu entier. L'impôt est de {t1} % (revenu × {t1} div 100) sur la part jusqu'à {s1}, et de {t2} % (div 100) sur la part au-delà de {s1}. Afficher l'impôt total.",
          lambda x, s1=s1, t1=t1, t2=t2: [min(x[0], s1) * t1 // 100 + max(0, x[0] - s1) * t2 // 100], hi=800)
for nom, sens in (("croissant", 1), ("décroissant", -1)):
    E(C, D, f"Trier trois nombres ({nom})", f"Lire trois entiers et les afficher par ordre {nom}, un par ligne (sans tableau).",
      lambda x, sens=sens: sorted(x, reverse=sens < 0), k=3, hi=30)
for a in range(1, 4):
    for b in range(0, 3):
        for c in range(2, 5):
            for d in (1, 2, 5):
                E(FO, D, f"Composition f({a}x+{b}) de g({c}x+{d})", f"Écrire deux fonctions F(x) = {a}×x + {b} et G(x) = {c}×x + {d}. Lire x et afficher F(G(x)), puis G(F(x)), chacun sur une ligne.",
                  lambda x, a=a, b=b, c=c, d=d: [a * (c * x[0] + d) + b, c * (a * x[0] + b) + d], lo=-10, hi=10)
for p in range(1, 11):
    E(I, F, f"Compte à rebours de {p} en {p}", f"Lire n (entre 1 et 30). Avec TantQue, afficher n, n - {p}, n - {2 * p}, ... tant que la valeur est strictement positive, un nombre par ligne.",
      lambda x, p=p: list(range(x[0], 0, -p)), lo=1, hi=30)
for k in range(2, 11):
    E(I, F, f"Puissances de {k} jusqu'à n", f"Lire n (entre 1 et 500). Avec TantQue, afficher, un par ligne, les puissances de {k} ({k}^0 = 1, {k}^1, ...) inférieures ou égales à n.",
      lambda x, k=k: [k ** i for i in range(40) if k ** i <= x[0]], lo=1, hi=500)
for k in range(2, 21):
    E(I, F, f"Prochain multiple de {k}", f"Lire n positif ou nul. Afficher le plus petit multiple de {k} strictement supérieur à n.",
      lambda x, k=k: [(x[0] // k + 1) * k], hi=300)
for a in range(2, 21):
    E(FO, F, f"Fonction multiplier par {a}", f"Écrire une fonction Fois{a}(x) qui renvoie x × {a}. Lire x et afficher Fois{a}(x).",
      lambda x, a=a: [x[0] * a], lo=-20, hi=50)
for c in range(1, 21):
    E(FO, F, f"Plus petit de x et {c}", f"Écrire une fonction PetitEntre(x, y) qui renvoie le plus petit de deux entiers. Lire x et afficher PetitEntre(x, {c}).",
      lambda x, c=c: [min(x[0], c)], lo=-10, hi=40)


def exercices():
    """Produit (thème, titre, niveau, énoncé, (entrées exemple, sortie exemple), [(entrées, sortie), ...])."""
    for theme, niveau, titre, enonce, f, gen in LISTE:
        r, vus = random.Random(titre), []
        for _ in range(300):
            x = gen(r)
            if x not in vus:
                vus.append(x)
            if len(vus) == 6:
                break
        paires = ["\n".join(map(str, x)) for x in vus], ["\n".join(str(v) for v in f(x)) for x in vus]
        yield theme, titre, niveau, enonce, (paires[0][0], paires[1][0]), list(zip(paires[0][1:], paires[1][1:]))
