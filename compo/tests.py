from django.test import TestCase
from .models import Utilisateur


class ConnexionTests(TestCase):
    def test_etudiant(self):
        Utilisateur.objects.create_user("21INF001", password="Secret-123")
        r = self.client.post("/connexion/", {"username": "21INF001", "password": "Secret-123"}, follow=True)
        self.assertContains(r, "21INF001")
        self.assertEqual(self.client.get("/enseignant/").status_code, 302)

    def test_enseignant(self):
        self.client.force_login(Utilisateur.objects.create_superuser("prof", password="Secret-123"))
        self.assertRedirects(self.client.get("/"), "/enseignant/")


from .models import Composition, Copie, Exercice, TestCache
from .tirage import TirageImpossible, creer_copie


class TirageTests(TestCase):
    def setUp(self):
        for niveau in "FMD":
            for i in range(3):
                e = Exercice.objects.create(titre=f"{niveau}{i}", enonce="x", niveau=niveau, sortie_attendue="1")
                TestCache.objects.create(exercice=e, entrees="", sortie_attendue="SECRET-" + e.titre)
        self.compo = Composition.objects.create(titre="C", nb_facile=2, nb_moyen=1, nb_difficile=1, ouverte=True)

    def test_repartition_identique_et_sujet_stable(self):
        for i in range(5):
            etu = Utilisateur.objects.create_user(f"e{i}", password="x")
            copie = creer_copie(etu, self.compo)
            niveaux = sorted(r.exercice.niveau for r in copie.reponses.all())
            self.assertEqual(niveaux, ["D", "F", "F", "M"])
            avant = [r.exercice_id for r in copie.reponses.all()]
            apres = [r.exercice_id for r in creer_copie(etu, self.compo).reponses.all()]
            self.assertEqual(avant, apres)

    def test_page_sans_tests_caches(self):
        etu = Utilisateur.objects.create_user("e", password="x")
        self.client.force_login(etu)
        self.client.post(f"/composer/{self.compo.pk}/demarrer/")
        r = self.client.get(f"/composer/{self.compo.pk}/")
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "SECRET-")

    def test_banque_insuffisante(self):
        self.compo.nb_difficile = 9
        self.compo.save()
        with self.assertRaises(TirageImpossible):
            creer_copie(Utilisateur.objects.create_user("z", password="x"), self.compo)
        self.assertEqual(Copie.objects.count(), 0)


from .models import Theme


class ThemeTests(TestCase):
    def test_le_tirage_reste_dans_le_theme(self):
        a, b = Theme.objects.create(nom="A"), Theme.objects.create(nom="B")
        for th in (a, b):
            for niv in "FMD":
                for i in range(3):
                    Exercice.objects.create(titre=f"{th}{niv}{i}", enonce="x", niveau=niv,
                                            sortie_attendue="1", theme=th)
        compo = Composition.objects.create(titre="C", theme=a, nb_facile=1, nb_moyen=1, nb_difficile=2, ouverte=True)
        for i in range(6):
            copie = creer_copie(Utilisateur.objects.create_user(f"u{i}", password="x"), compo)
            self.assertEqual({r.exercice.theme_id for r in copie.reponses.all()}, {a.id})
            self.assertEqual(copie.reponses.count(), 4)


import json
from .models import Reponse


class SoumissionTests(TestCase):
    def test_note_apres_soumission(self):
        ex = Exercice.objects.create(titre="S", enonce="x", niveau="F", sortie_attendue="8", bareme=4)
        TestCache.objects.create(exercice=ex, entrees="1\n2", sortie_attendue="3")
        TestCache.objects.create(exercice=ex, entrees="5\n5", sortie_attendue="10")
        compo = Composition.objects.create(titre="C", nb_facile=1, nb_moyen=0, nb_difficile=0, ouverte=True)
        etu = Utilisateur.objects.create_user("e", password="x")
        self.client.force_login(etu)
        self.client.post(f"/composer/{compo.pk}/demarrer/")
        code = "Variables a, b : Entier\nDébut\n lire(a, b)\n ecrire(a + b)\nFin"
        url = f"/composer/{compo.pk}/1/"
        r = self.client.post(url + "tester/", json.dumps({"code": code}), content_type="application/json")
        self.assertFalse(r.json()["ok"])
        r = self.client.post(url + "soumettre/", json.dumps({"code": code}), content_type="application/json")
        self.assertEqual((r.json()["note"], r.json()["reussis"]), ("4.00", 2))
        r = self.client.post(url + "soumettre/", json.dumps({"code": code}), content_type="application/json")
        self.assertEqual(r.status_code, 403)
        self.assertContains(self.client.get(f"/composer/{compo.pk}/"), "Note totale")


from .models import SortieOnglet


class SortieTests(TestCase):
    def test_journal_des_sorties(self):
        compo = Composition.objects.create(titre="C", nb_facile=0, nb_moyen=0, nb_difficile=0, ouverte=True)
        etu = Utilisateur.objects.create_user("e", password="x")
        self.client.force_login(etu)
        self.client.post(f"/composer/{compo.pk}/demarrer/")
        self.assertEqual(self.client.post(f"/composer/{compo.pk}/sortie/").status_code, 200)
        self.assertEqual(SortieOnglet.objects.count(), 1)
        page = self.client.get(f"/composer/{compo.pk}/")
        self.assertContains(page, 'data-surveille="1"')


from datetime import timedelta
from django.utils import timezone
from .models import Incident


class IncidentTests(TestCase):
    def setUp(self):
        Exercice.objects.create(titre="S", enonce="x", niveau="F", sortie_attendue="1")
        self.compo = Composition.objects.create(titre="C", nb_facile=1, nb_moyen=0, nb_difficile=0, ouverte=True)
        self.client.force_login(Utilisateur.objects.create_user("e", password="x"))
        self.client.post(f"/composer/{self.compo.pk}/demarrer/")

    def test_collage_suspect(self):
        r = self.client.post(f"/composer/{self.compo.pk}/1/sauver/", json.dumps({"code": "x" * 500}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Incident.objects.filter(genre="collage suspect").count(), 1)

    def test_frappe_normale_sans_incident(self):
        self.client.post(f"/composer/{self.compo.pk}/1/sauver/", json.dumps({"code": "Algorithme A\nDébut\nFin"}), content_type="application/json")
        self.assertEqual(Incident.objects.count(), 0)

    def test_silence_du_navigateur(self):
        copie = Copie.objects.get()
        copie.dernier_battement = timezone.now() - timedelta(seconds=300)
        copie.save()
        self.client.post(f"/composer/{self.compo.pk}/battement/")
        self.assertEqual(Incident.objects.filter(genre="suivi interrompu").count(), 1)
