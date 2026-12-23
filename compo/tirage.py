import random

from django.db import transaction

from .models import Copie, Exercice, Niveau, Reponse

_hasard = random.SystemRandom()


class TirageImpossible(Exception):
    pass


def creer_copie(etudiant, composition):
    """Renvoie la copie de l'étudiant ; le tirage n'a lieu qu'à la première fois,
    puis il est lu en base : actualiser ou revenir ne change jamais le sujet."""
    with transaction.atomic():
        copie, creee = Copie.objects.get_or_create(composition=composition, etudiant=etudiant)
        if creee:
            repartition = composition.repartition()
            ordre = 1
            for niveau in (Niveau.FACILE, Niveau.MOYEN, Niveau.DIFFICILE):
                voulus = repartition[niveau]
                banque = Exercice.objects.filter(niveau=niveau)
                if composition.theme_id:
                    banque = banque.filter(theme_id=composition.theme_id)
                ids = list(banque.values_list("id", flat=True))
                if len(ids) < voulus:
                    raise TirageImpossible(
                        f"La banque{' (' + composition.theme.nom + ')' if composition.theme_id else ''} contient {len(ids)} exercice(s) {Niveau(niveau).label.lower()}(s) "
                        f"pour {voulus} demandé(s). Prévenez l'enseignant.")
                for exercice_id in _hasard.sample(ids, voulus):
                    Reponse.objects.create(copie=copie, exercice_id=exercice_id, ordre=ordre)
                    ordre += 1
    return copie
