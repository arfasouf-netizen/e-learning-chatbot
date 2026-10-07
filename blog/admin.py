from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Article, Categorie

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom', 'slug')
    prepopulated_fields = {'slug': ('nom',)}

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('titre', 'auteur', 'categorie', 'statut', 'date_publication')
    list_filter = ('statut', 'categorie', 'date_publication')
    search_fields = ('titre', 'contenu')
    prepopulated_fields = {'slug': ('titre',)}
    actions = ['publier_articles', 'depublier_articles']

    def publier_articles(self, request, queryset):
        from django.utils import timezone
        count = queryset.update(statut='publie', date_publication=timezone.now())
        self.message_user(request, f"{count} article(s) publié(s).")
    publier_articles.short_description = "Publier les articles sélectionnés"

    def depublier_articles(self, request, queryset):
        count = queryset.update(statut='brouillon')
        self.message_user(request, f"{count} article(s) mis en brouillon.")
    depublier_articles.short_description = "Mettre en brouillon"

    # blog/admin.py (ajout)

from .models import Commentaire

@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('article', 'auteur', 'pseudo', 'contenu_court', 'date_creation', 'approuve')
    list_filter = ('approuve', 'date_creation')
    search_fields = ('contenu', 'pseudo', 'auteur__username')
    actions = ['approuver_commentaires', 'desapprouver_commentaires']

    def contenu_court(self, obj):
        return obj.contenu[:50] + ('...' if len(obj.contenu) > 50 else '')
    contenu_court.short_description = "Contenu (extrait)"

    def approuver_commentaires(self, request, queryset):
        queryset.update(approuve=True)
        self.message_user(request, f"{queryset.count()} commentaire(s) approuvé(s).")
    approuver_commentaires.short_description = "Approuver les commentaires sélectionnés"

    def desapprouver_commentaires(self, request, queryset):
        queryset.update(approuve=False)
        self.message_user(request, f"{queryset.count()} commentaire(s) désapprouvé(s).")
    desapprouver_commentaires.short_description = "Désapprouver les commentaires sélectionnés"