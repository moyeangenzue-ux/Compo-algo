from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from compo import views

urlpatterns = [
    path("enseignant/", admin.site.urls),
    path("", views.accueil, name="accueil"),
    path("composer/<int:pk>/demarrer/", views.demarrer, name="demarrer"),
    path("composer/<int:pk>/", views.composer, name="composer"),
    path("composer/<int:pk>/battement/", views.battement, name="battement"),
    path("composer/<int:pk>/sortie/", views.sortie, name="sortie"),
    path("composer/<int:pk>/<int:ordre>/<str:nom>/", views.action, name="action"),
    path("connexion/", auth.LoginView.as_view(template_name="connexion.html",
         redirect_authenticated_user=True), name="connexion"),
    path("deconnexion/", auth.LogoutView.as_view(), name="deconnexion"),
]
