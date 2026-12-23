from django.contrib.auth.models import AbstractUser
from datetime import timedelta

from django.db import models
from django.utils import timezone


class Utilisateur(AbstractUser):
    """Étudiant : username = matricule. Enseignant : compte superutilisateur."""
    class Meta(AbstractUser.Meta):
        verbose_name = "utilisateur"

    def __str__(self):
        return f"{self.username} - {self.get_full_name()}"


class Niveau(models.TextChoices):
    FACILE = "F", "Facile"
    MOYEN = "M", "Moyen"
    DIFFICILE = "D", "Difficile"


class Theme(models.Model):
    nom = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "thème"

    def __str__(self):
        return self.nom


class Exercice(models.Model):
    titre = models.CharField(max_length=150)
    enonce = models.TextField("énoncé")
    niveau = models.CharField(max_length=1, choices=Niveau.choices)
    exemple_entrees = models.TextField("exemple d'entrées", blank=True, help_text="Une valeur par ligne")
    sortie_attendue = models.TextField()
    bareme = models.PositiveSmallIntegerField("barème (points)", default=5)
    theme = models.ForeignKey(Theme, models.PROTECT, null=True, blank=True, verbose_name="thème")

    def __str__(self):
        return self.titre


class TestCache(models.Model):
    exercice = models.ForeignKey(Exercice, models.CASCADE, related_name="tests")
    entrees = models.TextField("entrées", blank=True)
    sortie_attendue = models.TextField()

    class Meta:
        verbose_name = "test caché"
        verbose_name_plural = "tests cachés"


class Composition(models.Model):
    titre = models.CharField(max_length=150)
    duree_minutes = models.PositiveSmallIntegerField("durée (minutes)", default=60)
    nb_facile = models.PositiveSmallIntegerField("exercices faciles", default=1)
    nb_moyen = models.PositiveSmallIntegerField("exercices moyens", default=1)
    nb_difficile = models.PositiveSmallIntegerField("exercices difficiles", default=0)
    ouverte = models.BooleanField(default=False)
    theme = models.ForeignKey(Theme, models.PROTECT, null=True, blank=True, verbose_name="thème",
                              help_text="Le tirage se fait dans ce thème. Vide : toute la banque.")

    def __str__(self):
        return self.titre

    def repartition(self):
        return {Niveau.FACILE: self.nb_facile, Niveau.MOYEN: self.nb_moyen,
                Niveau.DIFFICILE: self.nb_difficile}


class Copie(models.Model):
    composition = models.ForeignKey(Composition, models.PROTECT, related_name="copies")
    etudiant = models.ForeignKey(Utilisateur, models.PROTECT, related_name="copies")
    debut = models.DateTimeField(auto_now_add=True)
    soumise_le = models.DateTimeField(null=True, blank=True)
    dernier_battement = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["composition", "etudiant"], name="une_copie_par_etudiant")]

    def __str__(self):
        return f"{self.etudiant} / {self.composition}"

    @property
    def fin(self):
        return self.debut + timedelta(minutes=self.composition.duree_minutes)

    @property
    def terminee(self):
        return self.soumise_le is not None or timezone.now() >= self.fin


class Reponse(models.Model):
    """Un exercice tiré pour une copie : c'est l'enregistrement du sujet."""
    copie = models.ForeignKey(Copie, models.CASCADE, related_name="reponses")
    exercice = models.ForeignKey(Exercice, models.PROTECT)
    ordre = models.PositiveSmallIntegerField()
    code = models.TextField(blank=True)
    note = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    sauve_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["ordre"]
        constraints = [models.UniqueConstraint(fields=["copie", "exercice"], name="exercice_unique_par_copie")]


class SortieOnglet(models.Model):
    copie = models.ForeignKey(Copie, models.CASCADE, related_name="sorties")
    moment = models.DateTimeField(auto_now_add=True)


class Incident(models.Model):
    """Anomalie détectée côté serveur (collage suspect, suivi du navigateur interrompu...)."""
    copie = models.ForeignKey(Copie, models.CASCADE, related_name="incidents")
    moment = models.DateTimeField(auto_now_add=True)
    genre = models.CharField(max_length=40)
    detail = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["moment"]
