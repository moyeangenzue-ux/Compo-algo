"""Interpréteur du pseudo-code français. Pur Python : aucun eval, aucun accès système."""
import re
import sys
import time
import unicodedata

TROP_LONG = "Exécution trop longue (boucle infinie ?)"


class ErreurAlgo(Exception):
    def __init__(self, message, ligne=None):
        super().__init__(f"Ligne {ligne} : {message}" if ligne else message)


class Retour(Exception):
    def __init__(self, valeur):
        self.valeur = valeur


def norm(mot):
    return "".join(c for c in unicodedata.normalize("NFD", mot) if unicodedata.category(c) != "Mn").lower()


JETON = re.compile(r"""\s+|//[^\n]*|(?P<num>\d+(?:\.\d+)?)|(?P<str>"[^"\n]*"|'[^'\n]*')|(?P<id>[^\W\d]\w*)"""
                   r"""|(?P<op><-|←|<=|>=|<>|!=|==|\.\.|[-+*/=<>()\[\],:;])""")


def tokeniser(src):
    src = re.sub(r"jusqu['’]\s*[aà]", "jusqua", src, flags=re.I)
    src = re.sub(r"tant[ \t]+que", "tantque", src, flags=re.I)
    src = re.sub(r"\bfin[ \t]+(si|pour|tantque|fonction|proc[eé]dure)\b", r"fin\1", src, flags=re.I)
    jetons, pos, ligne = [], 0, 1
    while pos < len(src):
        m = JETON.match(src, pos)
        if not m:
            raise ErreurAlgo(f"caractère inattendu « {src[pos]} »", ligne)
        if m.lastgroup:
            v = "<-" if m.group() == "←" else m.group()
            jetons.append((m.lastgroup, v, ligne))
        ligne += m.group().count("\n")
        pos = m.end()
    return jetons


DEFAUT = {"entier": lambda: 0, "reel": lambda: 0.0, "chaine": lambda: "", "caractere": lambda: "",
          "booleen": lambda: False, "tableau": dict}


class Parseur:
    def __init__(s, jetons):
        s.j, s.i = jetons, 0

    def vu(s, d=0):
        k = s.i + d
        return s.j[k] if k < len(s.j) else ("eof", "", s.j[-1][2] if s.j else 1)

    def mot(s, d=0):
        t = s.vu(d)
        return norm(t[1]) if t[0] == "id" else None

    def op(s, d=0):
        t = s.vu(d)
        return t[1] if t[0] == "op" else None

    def prendre(s):
        t = s.vu()
        s.i += 1
        return t

    def attendre_op(s, o):
        t = s.prendre()
        if t[0] != "op" or t[1] != o:
            raise ErreurAlgo(f"« {o} » attendu", t[2])

    def attendre_mot(s, mot):
        t = s.prendre()
        if t[0] != "id" or norm(t[1]) != mot:
            raise ErreurAlgo(f"« {mot} » attendu", t[2])

    def ident(s):
        t = s.prendre()
        if t[0] != "id":
            raise ErreurAlgo("nom attendu", t[2])
        return t[1]

    def programme(s):
        fonctions, globales, corps = {}, [], None
        while s.vu()[0] != "eof":
            m = s.mot()
            if m == "algorithme":
                s.prendre()
                s.ident()
            elif m in ("fonction", "procedure"):
                f = s.sous_programme()
                fonctions[f["nom"]] = f
            elif m in ("variables", "variable"):
                globales += s.declarations()
            elif m == "debut":
                s.prendre()
                corps = s.instructions({"fin"})
                s.attendre_mot("fin")
            else:
                raise ErreurAlgo("« Début » attendu", s.vu()[2])
        if corps is None:
            raise ErreurAlgo("il manque le bloc « Début … Fin »")
        return {"fonctions": fonctions, "globales": globales, "corps": corps}

    def type_(s):
        t = norm(s.ident())
        if t == "tableau":
            s.attendre_op("[")
            while s.op() != "]":
                if s.vu()[0] == "eof":
                    raise ErreurAlgo("« ] » attendu", s.vu()[2])
                s.prendre()
            s.prendre()
            s.attendre_mot("de")
            s.ident()
        elif t not in DEFAUT:
            raise ErreurAlgo(f"type inconnu « {t} »", s.vu()[2])
        return t

    def declarations(s):
        s.prendre()
        decls = []
        while s.vu()[0] == "id" and s.mot() not in ("debut", "fonction", "procedure", "variables", "variable"):
            noms = [norm(s.ident())]
            while s.op() == ",":
                s.prendre()
                noms.append(norm(s.ident()))
            s.attendre_op(":")
            type_ = s.type_()
            decls += [(n, type_) for n in noms]
        return decls

    def sous_programme(s):
        genre = s.mot()
        s.prendre()
        nom, params = norm(s.ident()), []
        if s.op() == "(":
            s.prendre()
            if s.op() != ")":
                noms, ref = [], False
                while True:
                    if s.mot() in ("var", "ref"):
                        s.prendre()
                        ref = True
                    noms.append(s.ident())
                    if s.op() == ",":
                        s.prendre()
                        continue
                    s.attendre_op(":")
                    s.type_()
                    params += [(norm(n), ref) for n in noms]
                    noms, ref = [], False
                    if s.op() in (",", ";"):
                        s.prendre()
                        continue
                    break
            s.attendre_op(")")
        if s.op() == ":":
            s.prendre()
            s.type_()
        locales = s.declarations() if s.mot() in ("variables", "variable") else []
        s.attendre_mot("debut")
        corps = s.instructions({"fin"})
        s.attendre_mot("fin")
        return {"nom": nom, "genre": genre, "params": params, "locales": locales, "corps": corps}

    def instructions(s, arrets):
        bloc = []
        while s.mot() not in arrets:
            if s.vu()[0] == "eof":
                raise ErreurAlgo("bloc non terminé : il manque Fin, FinSi, FinPour ou FinTantQue", s.vu()[2])
            bloc.append(s.instruction())
        return bloc

    def arguments(s):
        s.attendre_op("(")
        args = []
        if s.op() != ")":
            args.append(s.expr())
            while s.op() == ",":
                s.prendre()
                args.append(s.expr())
        s.attendre_op(")")
        return args

    def lvalue(s):
        t = s.prendre()
        if t[0] != "id":
            raise ErreurAlgo("variable attendue", t[2])
        if s.op() == "[":
            s.prendre()
            i = s.expr()
            s.attendre_op("]")
            return ("idx", t[2], norm(t[1]), i)
        return ("var", t[2], norm(t[1]))

    def instruction(s):
        t = s.vu()
        m, ln = s.mot(), t[2]
        if m == "si":
            s.prendre()
            c = s.expr()
            s.attendre_mot("alors")
            a, b = s.instructions({"sinon", "finsi"}), []
            if s.mot() == "sinon":
                s.prendre()
                b = s.instructions({"finsi"})
            s.attendre_mot("finsi")
            return ("si", ln, c, a, b)
        if m == "pour":
            s.prendre()
            v = s.lvalue()
            if s.op() == "<-":
                s.prendre()
            else:
                s.attendre_mot("de")
            d = s.expr()
            s.attendre_mot("a")
            f = s.expr()
            p = ("val", 1)
            if s.mot() == "pas":
                s.prendre()
                p = s.expr()
            s.attendre_mot("faire")
            corps = s.instructions({"finpour"})
            s.prendre()
            return ("pour", ln, v, d, f, p, corps)
        if m == "tantque":
            s.prendre()
            c = s.expr()
            s.attendre_mot("faire")
            corps = s.instructions({"fintantque"})
            s.prendre()
            return ("tantque", ln, c, corps)
        if m == "repeter":
            s.prendre()
            corps = s.instructions({"jusqua"})
            s.prendre()
            return ("repeter", ln, corps, s.expr())
        if m in ("lire", "saisir"):
            s.prendre()
            s.attendre_op("(")
            cibles = [s.lvalue()]
            while s.op() == ",":
                s.prendre()
                cibles.append(s.lvalue())
            s.attendre_op(")")
            return ("lire", ln, cibles)
        if m in ("ecrire", "afficher", "ecrireln"):
            s.prendre()
            return ("ecrire", ln, s.arguments())
        if m in ("retourner", "retourne", "renvoyer"):
            s.prendre()
            return ("ret", ln, s.expr())
        if t[0] != "id":
            raise ErreurAlgo("instruction attendue", ln)
        if s.op(1) == "(":
            nom = norm(s.prendre()[1])
            return ("appel", ln, nom, s.arguments())
        lv = s.lvalue()
        s.attendre_op("<-")
        return ("aff", ln, lv, s.expr())

    def binaire(s, suivant, ops, par_mot=False):
        g = suivant()
        while (s.mot() if par_mot else s.op()) in ops:
            t = s.prendre()
            g = ("bin", t[2], norm(t[1]), g, suivant())
        return g

    def expr(s):
        return s.binaire(lambda: s.binaire(s.non, ("et",), True), ("ou",), True)

    def non(s):
        if s.mot() == "non":
            s.prendre()
            return ("non", s.non())
        g = s.somme()
        while s.op() in ("=", "==", "<>", "!=", "<", ">", "<=", ">="):
            t = s.prendre()
            g = ("bin", t[2], t[1], g, s.somme())
        return g

    def somme(s):
        return s.binaire(s.terme, ("+", "-"))

    def terme(s):
        g = s.unaire()
        while s.op() in ("*", "/") or s.mot() in ("div", "mod"):
            t = s.prendre()
            g = ("bin", t[2], norm(t[1]), g, s.unaire())
        return g

    def unaire(s):
        if s.op() == "-":
            s.prendre()
            return ("neg", s.unaire())
        t = s.prendre()
        if t[0] == "num":
            return ("val", float(t[1]) if "." in t[1] else int(t[1]))
        if t[0] == "str":
            return ("val", t[1][1:-1])
        if t[0] == "op" and t[1] == "(":
            e = s.expr()
            s.attendre_op(")")
            return e
        if t[0] == "id":
            m = norm(t[1])
            if m in ("vrai", "faux"):
                return ("val", m == "vrai")
            if s.op() == "(":
                return ("appelf", t[2], m, s.arguments())
            if s.op() == "[":
                s.prendre()
                i = s.expr()
                s.attendre_op("]")
                return ("idx", t[2], m, i)
            return ("var", t[2], m)
        raise ErreurAlgo("expression attendue", t[2])


def texte(v):
    if v is True:
        return "vrai"
    if v is False:
        return "faux"
    if isinstance(v, float):
        return str(int(v)) if v == int(v) and abs(v) < 1e15 else "%.10g" % v
    return "" if v is None else str(v)


def convertir(brut, modele, ln):
    brut = brut.strip()
    try:
        if isinstance(modele, bool):
            return norm(brut) in ("vrai", "true", "1")
        if isinstance(modele, int):
            return int(brut)
        if isinstance(modele, float):
            return float(brut.replace(",", "."))
        if isinstance(modele, str):
            return brut
        return int(brut)
    except ValueError:
        raise ErreurAlgo(f"la valeur lue « {brut} » ne convient pas au type de la variable", ln)


class Machine:
    def __init__(s, prog, entrees, delai):
        s.fn, s.entrees, s.sortie, s.pas, s.taille, s.prof = prog["fonctions"], list(entrees), [], 0, 0, 0
        s.prog, s.glob, s.fin = prog, s.init(prog["globales"]), time.monotonic() + delai

    @staticmethod
    def init(decls):
        return {n: DEFAUT[t]() for n, t in decls}

    def lancer(s):
        s.bloc(s.prog["corps"], s.glob)

    def texte_sortie(s):
        return "".join(l + "\n" for l in s.sortie)

    def tick(s, ln):
        s.pas += 1
        if s.pas % 1024 == 0 and time.monotonic() > s.fin:
            raise ErreurAlgo(TROP_LONG, ln)

    def cherche(s, nom, env, ln):
        if nom in env:
            return env
        if nom in s.glob:
            return s.glob
        raise ErreurAlgo(f"variable « {nom} » non déclarée", ln)

    def vrai(s, v, ln):
        if isinstance(v, bool):
            return v
        raise ErreurAlgo("une condition doit valoir vrai ou faux", ln)

    def affecter(s, lv, valeur, env):
        cible = s.cherche(lv[2], env, lv[1])
        if lv[0] == "var":
            cible[lv[2]] = valeur
        else:
            if not isinstance(cible[lv[2]], dict):
                raise ErreurAlgo(f"« {lv[2]} » n'est pas un tableau", lv[1])
            cible[lv[2]][s.eval(lv[3], env)] = valeur

    def bloc(s, instructions, env):
        for ins in instructions:
            s.exec(ins, env)

    def exec(s, ins, env):
        k, ln = ins[0], ins[1]
        s.tick(ln)
        if k == "aff":
            s.affecter(ins[2], s.eval(ins[3], env), env)
        elif k == "si":
            s.bloc(ins[3] if s.vrai(s.eval(ins[2], env), ln) else ins[4], env)
        elif k == "pour":
            i, fin, pas = s.eval(ins[3], env), s.eval(ins[4], env), s.eval(ins[5], env)
            if pas == 0:
                raise ErreurAlgo("le pas d'une boucle Pour ne peut pas être 0", ln)
            while (i <= fin) if pas > 0 else (i >= fin):
                s.tick(ln)
                s.affecter(ins[2], i, env)
                s.bloc(ins[6], env)
                i += pas
        elif k == "tantque":
            while s.vrai(s.eval(ins[2], env), ln):
                s.tick(ln)
                s.bloc(ins[3], env)
        elif k == "repeter":
            while True:
                s.tick(ln)
                s.bloc(ins[2], env)
                if s.vrai(s.eval(ins[3], env), ln):
                    break
        elif k == "lire":
            for lv in ins[2]:
                if not s.entrees:
                    raise ErreurAlgo("il n'y a plus de valeur à lire (complétez les entrées)", ln)
                brut = s.entrees.pop(0)
                cible = s.cherche(lv[2], env, ln)[lv[2]]
                modele = cible.get(s.eval(lv[3], env)) if lv[0] == "idx" and isinstance(cible, dict) else cible
                s.affecter(lv, convertir(brut, modele, ln), env)
        elif k == "ecrire":
            ligne = "".join(texte(s.eval(a, env)) for a in ins[2])
            s.taille += len(ligne) + 1
            if s.taille > 20000:
                raise ErreurAlgo("trop de texte affiché", ln)
            s.sortie.append(ligne)
        elif k == "appel":
            s.appeler(ins[2], ins[3], env, ln)
        elif k == "ret":
            raise Retour(s.eval(ins[2], env))

    def appeler(s, nom, args, env, ln):
        f = s.fn.get(nom)
        if not f:
            raise ErreurAlgo(f"fonction ou procédure « {nom} » inconnue", ln)
        if len(args) != len(f["params"]):
            raise ErreurAlgo(f"« {nom} » attend {len(f['params'])} argument(s)", ln)
        if s.prof >= 100:
            raise ErreurAlgo("récursion trop profonde", ln)
        local, retours = s.init(f["locales"]), []
        if f["genre"] == "fonction":
            local[nom] = None
        for (pn, ref), a in zip(f["params"], args):
            local[pn] = s.eval(a, env)
            if ref and a[0] in ("var", "idx"):
                retours.append((pn, a))
        s.prof += 1
        try:
            s.bloc(f["corps"], local)
            res = local.get(nom) if f["genre"] == "fonction" else None
        except Retour as r:
            res = r.valeur
        finally:
            s.prof -= 1
        for pn, a in retours:
            s.affecter(a, local[pn], env)
        return res

    def eval(s, e, env):
        k = e[0]
        if k == "val":
            return e[1]
        if k == "var":
            return s.cherche(e[2], env, e[1])[e[2]]
        if k == "idx":
            tab = s.cherche(e[2], env, e[1])[e[2]]
            if not isinstance(tab, dict):
                raise ErreurAlgo(f"« {e[2]} » n'est pas un tableau", e[1])
            return tab.get(s.eval(e[3], env), 0)
        if k == "neg":
            return -s.eval(e[1], env)
        if k == "non":
            return not s.vrai(s.eval(e[1], env), 0)
        if k == "appelf":
            res = s.appeler(e[2], e[3], env, e[1])
            if res is None:
                raise ErreurAlgo(f"« {e[2]} » ne renvoie aucune valeur", e[1])
            return res
        ln, o = e[1], e[2]
        a = s.eval(e[3], env)
        if o == "et":
            return s.vrai(a, ln) and s.vrai(s.eval(e[4], env), ln)
        if o == "ou":
            return s.vrai(a, ln) or s.vrai(s.eval(e[4], env), ln)
        b = s.eval(e[4], env)
        try:
            if o == "+": return a + b
            if o == "-": return a - b
            if o == "*": return a * b
            if o == "/": return a / b
            if o == "div": return a // b
            if o == "mod": return a % b
            if o in ("=", "=="): return a == b
            if o in ("<>", "!="): return a != b
            if o == "<": return a < b
            if o == ">": return a > b
            if o == "<=": return a <= b
            return a >= b
        except ZeroDivisionError:
            raise ErreurAlgo("division par zéro", ln)
        except TypeError:
            raise ErreurAlgo("opération impossible entre ces valeurs", ln)


def normaliser(txt):
    return "\n".join(l.rstrip() for l in txt.strip().splitlines())


def executer(source, entrees, delai=3.0):
    """Renvoie (sortie, erreur) ; erreur vaut None si tout s'est bien passé."""
    machine, ancienne = None, sys.getrecursionlimit()
    try:
        if len(source) > 20000:
            raise ErreurAlgo("programme trop long")
        machine = Machine(Parseur(tokeniser(source)).programme(), entrees, delai)
        sys.setrecursionlimit(max(ancienne, 5000))
        machine.lancer()
        return machine.texte_sortie(), None
    except ErreurAlgo as e:
        return (machine.texte_sortie() if machine else ""), str(e)
    except RecursionError:
        return (machine.texte_sortie() if machine else ""), "Expression ou récursion trop profonde."
    except Exception:
        return "", "Erreur interne de l'interpréteur."
    finally:
        sys.setrecursionlimit(ancienne)
