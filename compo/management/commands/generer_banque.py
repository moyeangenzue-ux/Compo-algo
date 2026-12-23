from django.core.management.base import BaseCommand
from django.db import transaction

from compo.generateur import THEMES, exercices
from compo.models import Exercice, TestCache, Theme

BAREME = {"F": 4, "M": 6, "D": 10}


class Command(BaseCommand):
    help = "Ajoute plus de 1000 exercices (par thème, tests cachés inclus). Les titres déjà présents sont ignorés."

    @transaction.atomic
    def handle(self, *args, **options):
        themes = {nom: Theme.objects.get_or_create(nom=nom)[0] for nom in THEMES}
        existants = set(Exercice.objects.values_list("titre", flat=True))
        nouveaux = [e for e in exercices() if e[1] not in existants]
        Exercice.objects.bulk_create([
            Exercice(titre=titre, enonce=enonce, niveau=niveau, exemple_entrees=exemple[0],
                     sortie_attendue=exemple[1], bareme=BAREME[niveau], theme=themes[theme])
            for theme, titre, niveau, enonce, exemple, _ in nouveaux], batch_size=200)
        ids = dict(Exercice.objects.filter(theme__in=themes.values()).values_list("titre", "id"))
        TestCache.objects.bulk_create([
            TestCache(exercice_id=ids[titre], entrees=e, sortie_attendue=s)
            for _, titre, _, _, _, tests in nouveaux for e, s in tests], batch_size=500)
        self.stdout.write(f"{len(nouveaux)} exercice(s) ajouté(s), {len(existants)} déjà présent(s) ignoré(s).")
        for nom, theme in themes.items():
            n = {niv: Exercice.objects.filter(theme=theme, niveau=niv).count() for niv in "FMD"}
            self.stdout.write(f"{nom} : {n['F']} faciles, {n['M']} moyens, {n['D']} difficiles")
