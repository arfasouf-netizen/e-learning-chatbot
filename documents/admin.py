from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('titre', 'type', 'cours', 'date_import', 'importe_par')
    list_filter = ('type', 'date_import', 'cours')
    search_fields = ('titre', 'contenu_extrait')
    readonly_fields = ('contenu_extrait', 'date_import')
    fields = ('titre', 'description', 'fichier', 'type', 'cours', 'contenu_extrait', 'importe_par', 'date_import')