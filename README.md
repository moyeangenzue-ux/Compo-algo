# Compo Algo : composition d'algorithmique en ligne

Application web (Django + SQLite) pour faire composer des étudiants en **pseudo-code français**.
L'enseignant prépare les exercices et les compositions ; chaque étudiant reçoit un sujet tiré au
hasard, écrit son algorithme dans un éditeur, le teste, le soumet et obtient sa note.

## Fonctionnalités

- **Enseignant** (espace `/enseignant/`) : exercices (énoncé, niveau, thème, exemple, sortie attendue,
  barème, tests cachés), compositions (durée, nombre d'exercices par niveau, thème), notes et incidents.
- **Étudiant** : connexion avec son matricule, sujet aléatoire enregistré (actualiser ne le change pas),
  éditeur, terminal, « Exécuter », « Tester l'exemple », « Soumettre » (note immédiate par exercice),
  chronomètre, sauvegarde automatique, soumission à la fin du temps.
- **Interpréteur maison** (sans `eval`) : Algorithme, Variables, Début, Fin, lire, ecrire, `<-`, div, mod,
  Si/Sinon, Pour, TantQue, Répéter, Fonction, Procédure (`var`), tableaux.
- **Correction côté serveur** : les tests cachés et les corrigés ne sont jamais envoyés au navigateur.
- **Banque d'environ 1 300 exercices** par thème (Séquentielle, Conditionnelle, Boucle, Itérative,
  Tableau, Fonction), générée avec sorties calculées par Python.
- **Contrôle** : plein écran, copier-coller bloqué, filigrane nom + matricule, journal des sorties d'onglet,
  détection côté serveur des collages et des interruptions du suivi.

## Installation (développement)

```bash
git clone https://github.com/VOTRE-COMPTE/compo-algo.git
cd compo-algo
python -m venv .venv
source .venv/bin/activate          # Windows (Git Bash) : source .venv/Scripts/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # compte enseignant
python manage.py charger_exercices --maj
python manage.py generer_banque
python manage.py runserver
```

Ouvrir http://127.0.0.1:8000 (étudiants) et http://127.0.0.1:8000/enseignant/ (enseignant).

1. Dans `/enseignant/` > Compositions, choisir le **thème** de chaque composition et cocher **Ouverte**.
2. Créer les étudiants dans Utilisateurs (matricule = identifiant) ou avec un fichier CSV :
   `python manage.py importer_etudiants liste.csv` (colonnes `matricule,nom,prenom,mot_de_passe`).

Tests : `python manage.py test`

## Configuration

| Variable | Rôle | Défaut |
|---|---|---|
| `DJANGO_SECRET_KEY` | clé secrète (obligatoire hors développement) | clé de développement |
| `DJANGO_DEBUG` | `0` pour la production | `1` |
| `DJANGO_HOSTS` | domaines autorisés, séparés par des virgules | `localhost,127.0.0.1` |
| `DJANGO_CSRF` | origines https de confiance, ex. `https://exemple.org` | vide |

## Avertissements

- Le contrôle anti-triche tourne en grande partie dans le navigateur : il dissuade et laisse des traces,
  mais ne remplace pas une surveillance en salle. Une photo de l'écran ou un second appareil ne peuvent
  pas être détectés.
- Le plein écran n'existe pas sur iPhone (limite du navigateur).
- La mise en production (HTTPS, fichiers statiques, serveur WSGI, sauvegardes de `db.sqlite3`) n'est pas
  encore documentée. Ne publiez jamais `db.sqlite3` : il contient les comptes et les copies.
- Les sorties attendues des exercices générés sont calculées par programme ; relisez les énoncés
  ambigus avant une vraie composition.

## Licence

À définir par l'auteur (ajouter un fichier `LICENSE`).
