from decimal import Decimal

from django.utils import timezone

from .interpreteur import TROP_LONG, executer, normaliser
from .models import Reponse


def corriger(exercice, code):
    """Exécute les tests cachés côté serveur : renvoie (note, réussis, total)."""
    tests, reussis, lent = list(exercice.tests.all()), 0, False
    for test in tests:
        if lent:
            break
        sortie, erreur = executer(code, test.entrees.splitlines())
        lent = bool(erreur) and TROP_LONG in erreur
        if erreur is None and normaliser(sortie) == normaliser(test.sortie_attendue):
            reussis += 1
    note = Decimal(exercice.bareme) * reussis / len(tests) if tests else Decimal(0)
    return note.quantize(Decimal("0.01")), reussis, len(tests)


def noter(reponse, code=None):
    """Note une réponse une seule fois. Renvoie (note, réussis, total), ou None si déjà notée."""
    code = reponse.code if code is None else code
    note, reussis, total = corriger(reponse.exercice, code)
    if not Reponse.objects.filter(pk=reponse.pk, note__isnull=True).update(code=code, note=note):
        return None
    return note, reussis, total


def finaliser(copie):
    for reponse in copie.reponses.filter(note__isnull=True).select_related("exercice"):
        noter(reponse)
    if copie.soumise_le is None:
        copie.soumise_le = timezone.now()
        copie.save(update_fields=["soumise_le"])
