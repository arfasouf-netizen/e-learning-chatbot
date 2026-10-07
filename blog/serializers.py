from rest_framework import serializers
from .models import Article, Categorie, Commentaire
from django.contrib.auth import get_user_model

User = get_user_model()

class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ['id', 'nom', 'slug']

class CommentaireSerializer(serializers.ModelSerializer):
    auteur_username = serializers.CharField(source='auteur.username', read_only=True)
    gravatar = serializers.SerializerMethodField()

    class Meta:
        model = Commentaire
        fields = ['id', 'auteur', 'auteur_username', 'pseudo', 'contenu', 'date_creation', 'approuve', 'gravatar']
        read_only_fields = ['auteur', 'date_creation', 'approuve']

    def get_gravatar(self, obj):
        return obj.get_gravatar(80)

class ArticleSerializer(serializers.ModelSerializer):
    auteur_username = serializers.CharField(source='auteur.username', read_only=True)
    categorie_nom = serializers.CharField(source='categorie.nom', read_only=True)
    commentaires = CommentaireSerializer(many=True, read_only=True)
    url_detail = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            'id', 'titre', 'slug', 'contenu', 'image', 'categorie', 'categorie_nom',
            'auteur', 'auteur_username', 'statut', 'date_creation', 'date_publication',
            'date_modification', 'commentaires', 'url_detail'
        ]
        read_only_fields = ['slug', 'auteur', 'date_creation', 'date_publication', 'date_modification']

    def get_url_detail(self, obj):
        from django.urls import reverse
        return reverse('blog:detail', kwargs={'slug': obj.slug})

class ArticleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ['titre', 'contenu', 'image', 'categorie', 'statut']