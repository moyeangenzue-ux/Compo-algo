import csv
from django.core.management.base import BaseCommand
from compo.models import Utilisateur


class Command(BaseCommand):
    help = "CSV avec en-tête : matricule,nom,prenom,mot_de_passe"

    def add_arguments(self, parser):
        parser.add_argument("fichier")

    def handle(self, *args, fichier, **options):
        crees = 0
        with open(fichier, encoding="utf-8-sig", newline="") as f:
            for ligne in csv.DictReader(f):
                matricule = ligne["matricule"].strip()
                if Utilisateur.objects.filter(username=matricule).exists():
                    continue
                Utilisateur.objects.create_user(
                    username=matricule, password=ligne["mot_de_passe"],
                    last_name=ligne["nom"], first_name=ligne["prenom"])
                crees += 1
        self.stdout.write(f"{crees} étudiant(s) créé(s)")
