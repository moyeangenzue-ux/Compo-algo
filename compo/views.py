import json
from datetime import timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .correction import finaliser, noter
from .interpreteur import executer, normaliser
from .models import Composition, Copie, Incident, SortieOnglet
from .tirage import TirageImpossible, creer_copie

SQUELETTE = "Algorithme MonAlgo\nVariables\n  \nDébut\n  \nFin"
GRACE = timedelta(seconds=15)
SYMBOLES = ["<-", "(", ")", "[", "]", '"', "<>", "<=", ">="]


def _controle_collage(copie, reponse, code):
    """Détection côté serveur (indépendante du JavaScript du navigateur) : beaucoup de
    caractères ajoutés en très peu de temps entre deux sauvegardes = collage probable."""
    maintenant = timezone.now()
    ancien = reponse.code or SQUELETTE
    saut = len(code) - len(ancien)
    duree = max(1.0, (maintenant - (reponse.sauve_le or copie.debut)).total_seconds())
    if saut > 80 and saut / duree > 12:
        Incident.objects.create(copie=copie, genre="collage suspect",
                                detail=f"exercice {reponse.ordre} : +{saut} caractères en {int(duree)} s")


@login_required
def accueil(request):
    if request.user.is_staff:
        return redirect("admin:index")
    copies = {c.composition_id: c for c in Copie.objects.filter(etudiant=request.user)}
    compositions = list(Composition.objects.filter(ouverte=True))
    for c in compositions:
        c.copie = copies.get(c.id)
    return render(request, "accueil.html", {"compositions": compositions})


@login_required
@require_POST
def demarrer(request, pk):
    if request.user.is_staff:
        return redirect("accueil")
    composition = get_object_or_404(Composition, pk=pk, ouverte=True)
    try:
        creer_copie(request.user, composition)
    except TirageImpossible as erreur:
        messages.error(request, str(erreur))
        return redirect("accueil")
    return redirect("composer", pk=pk)


@login_required
def composer(request, pk):
    if request.user.is_staff:
        return redirect("accueil")
    copie = get_object_or_404(Copie.objects.select_related("composition", "etudiant"),
                              composition_id=pk, etudiant=request.user)
    if copie.terminee:
        finaliser(copie)
    reponses = list(copie.reponses.select_related("exercice"))
    notes = [r.note for r in reponses if r.note is not None]
    contexte = {
        "copie": copie, "reponses": reponses, "symboles": SYMBOLES, "surveille": not copie.terminee, "squelette": SQUELETTE,
        "restant": 0 if copie.soumise_le else max(0, int((copie.fin - timezone.now()).total_seconds())),
        "total": sum(notes, Decimal(0)), "maximum": sum(r.exercice.bareme for r in reponses),
    }
    return render(request, "composer.html", contexte)


@login_required
@require_POST
def action(request, pk, ordre, nom):
    if request.user.is_staff or nom not in ("executer", "tester", "sauver", "soumettre"):
        raise Http404
    copie = get_object_or_404(Copie.objects.select_related("composition"), composition_id=pk, etudiant=request.user)
    reponse = get_object_or_404(copie.reponses.select_related("exercice"), ordre=ordre)
    exercice = reponse.exercice
    try:
        donnees = json.loads(request.body or b"{}")
    except ValueError:
        donnees = {}
    code = str(donnees.get("code", ""))[:20000]
    if copie.soumise_le or timezone.now() >= copie.fin + GRACE:
        return JsonResponse({"erreur": "La composition est terminée."}, status=403)
    if nom in ("sauver", "soumettre") and reponse.note is not None:
        return JsonResponse({"erreur": "Cet exercice est déjà soumis."}, status=403)
    if nom in ("sauver", "soumettre"):
        _controle_collage(copie, reponse, code)
    if nom == "sauver":
        reponse.code = code
        reponse.sauve_le = timezone.now()
        reponse.save(update_fields=["code", "sauve_le"])
        return JsonResponse({"ok": True})
    if nom == "executer":
        sortie, erreur = executer(code, str(donnees.get("entrees", "")).splitlines())
        return JsonResponse({"sortie": sortie, "erreur": erreur})
    if nom == "tester":
        sortie, erreur = executer(code, exercice.exemple_entrees.splitlines())
        ok = erreur is None and normaliser(sortie) == normaliser(exercice.sortie_attendue)
        return JsonResponse({"sortie": sortie, "erreur": erreur, "ok": ok})
    resultat = noter(reponse, code)
    if resultat is None:
        return JsonResponse({"erreur": "Cet exercice est déjà soumis."}, status=403)
    if not copie.reponses.filter(note__isnull=True).exists():
        finaliser(copie)
    note, reussis, total = resultat
    return JsonResponse({"note": str(note), "bareme": exercice.bareme, "reussis": reussis, "total": total})


@login_required
@require_POST
def sortie(request, pk):
    """Journal des sorties de l'onglet ou du plein écran pendant la composition."""
    if request.user.is_staff:
        raise Http404
    copie = get_object_or_404(Copie.objects.select_related("composition"), composition_id=pk, etudiant=request.user)
    if not copie.terminee:
        SortieOnglet.objects.create(copie=copie)
    return JsonResponse({"ok": True})


@login_required
@require_POST
def battement(request, pk):
    """Signal envoyé toutes les 10 s par la page. Un long silence est consigné : JavaScript coupé,
    page modifiée, connexion perdue..."""
    if request.user.is_staff:
        raise Http404
    copie = get_object_or_404(Copie.objects.select_related("composition"), composition_id=pk, etudiant=request.user)
    if not copie.terminee:
        maintenant = timezone.now()
        silence = (maintenant - (copie.dernier_battement or copie.debut)).total_seconds()
        if silence > 120:
            Incident.objects.create(copie=copie, genre="suivi interrompu", detail=f"{int(silence)} s sans signal du navigateur")
        copie.dernier_battement = maintenant
        copie.save(update_fields=["dernier_battement"])
    return JsonResponse({"ok": True})
