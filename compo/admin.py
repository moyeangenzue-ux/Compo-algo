from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .correction import finaliser
from .models import Incident, Theme, Utilisateur, Exercice, TestCache, Composition, Copie, Reponse

admin.site.site_header = "Espace enseignant"
admin.site.register(Utilisateur, UserAdmin)
admin.site.register(Theme)


class TestsInline(admin.TabularInline):
    model = TestCache
    extra = 2


@admin.register(Exercice)
class ExerciceAdmin(admin.ModelAdmin):
    list_display = ("titre", "theme", "niveau", "bareme")
    list_filter = ("theme", "niveau")
    search_fields = ("titre", "enonce")
    inlines = [TestsInline]


@admin.register(Composition)
class CompositionAdmin(admin.ModelAdmin):
    list_display = ("titre", "theme", "duree_minutes", "nb_facile", "nb_moyen", "nb_difficile", "ouverte")
    list_editable = ("theme", "ouverte")


class ReponsesInline(admin.TabularInline):
    model = Reponse
    extra = 0
    can_delete = False
    readonly_fields = ("exercice", "ordre", "code", "note")

    def has_add_permission(self, request, obj=None):
        return False


class IncidentsInline(admin.TabularInline):
    model = Incident
    extra = 0
    can_delete = False
    readonly_fields = ("moment", "genre", "detail")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Copie)
class CopieAdmin(admin.ModelAdmin):
    list_display = ("etudiant", "composition", "total", "soumise_le", "nb_sorties", "nb_incidents")
    list_filter = ("composition",)
    readonly_fields = ("composition", "etudiant", "debut", "soumise_le")
    inlines = [IncidentsInline, ReponsesInline]
    actions = ["corriger"]

    @admin.action(description="Corriger les copies terminées")
    def corriger(self, request, queryset):
        for copie in queryset:
            if copie.terminee:
                finaliser(copie)

    def has_add_permission(self, request):
        return False

    @admin.display(description="note")
    def total(self, copie):
        notes = [r.note for r in copie.reponses.all() if r.note is not None]
        return sum(notes) if notes else "-"

    @admin.display(description="incidents")
    def nb_incidents(self, copie):
        return copie.incidents.count()

    @admin.display(description="sorties d'onglet")
    def nb_sorties(self, copie):
        return copie.sorties.count()
