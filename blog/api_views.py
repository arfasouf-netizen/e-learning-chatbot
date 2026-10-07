from rest_framework import viewsets, permissions, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from .models import Article, Categorie, Commentaire
from .serializers import ArticleSerializer, CategorieSerializer, CommentaireSerializer, ArticleCreateSerializer
from notifications.models import Notification

class ArticleViewSet(viewsets.ModelViewSet):
    """
    API pour les articles du blog
    - GET /api/blog/articles/ → liste tous les articles publiés
    - GET /api/blog/articles/{id}/ → détail d'un article
    - POST /api/blog/articles/ → créer un article (authentification requise)
    - PUT/PATCH /api/blog/articles/{id}/ → modifier (auteur uniquement)
    - DELETE /api/blog/articles/{id}/ → supprimer (auteur uniquement)
    """
    queryset = Article.objects.filter(statut='publie')
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['categorie__slug', 'statut', 'auteur']
    search_fields = ['titre', 'contenu']
    ordering_fields = ['date_publication', 'date_creation']
    ordering = ['-date_publication']

    def get_queryset(self):
        # Les non-authentifiés voient uniquement les articles publiés
        if self.request.user.is_authenticated:
            # Les admins et auteurs voient aussi leurs brouillons
            user = self.request.user
            if user.is_staff:
                return Article.objects.all()
            return Article.objects.filter(
                models.Q(statut='publie') | models.Q(auteur=user)
            ).distinct()
        return Article.objects.filter(statut='publie')

    def perform_create(self, serializer):
        serializer.save(auteur=self.request.user)

    @action(detail=False, methods=['get'], url_path='categories')
    def categories_list(self, request):
        categories = Categorie.objects.all()
        serializer = CategorieSerializer(categories, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='commenter')
    def commenter(self, request, pk=None):
        article = self.get_object()
        serializer = CommentaireSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(
                article=article,
                auteur=request.user if request.user.is_authenticated else None,
                approuve=request.user.is_authenticated
            )
            # Envoyer une notification à l'auteur de l'article
            if article.auteur != request.user:
                Notification.objects.create(
                    user=article.auteur,
                    message=f"💬 {request.user.username} a commenté votre article '{article.titre}'",
                    type='info',
                    lien=article.get_absolute_url()
                )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CommentaireViewSet(viewsets.ModelViewSet):
    """
    API pour les commentaires
    """
    queryset = Commentaire.objects.filter(approuve=True)
    serializer_class = CommentaireSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        article_id = self.request.query_params.get('article')
        if article_id:
            return self.queryset.filter(article_id=article_id)
        return self.queryset