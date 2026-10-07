# courses/admin.py

from django.contrib import admin
from .models import Cours, Lecon, Progression

@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ('titre', 'instructeur', 'est_publie')  # colonnes existantes
    list_filter = ('est_publie',)
    search_fields = ('titre', 'description')


@admin.register(Lecon)
class LeconAdmin(admin.ModelAdmin):
    list_display = ('titre', 'cours', 'ordre')
    list_filter = ('cours',)
    search_fields = ('titre',)


@admin.register(Progression)
class ProgressionAdmin(admin.ModelAdmin):
    list_display = ('apprenant', 'lecon', 'statut', 'derniere_visite')
    list_filter = ('statut',)
    search_fields = ('apprenant__username',)