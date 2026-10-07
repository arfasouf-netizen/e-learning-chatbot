from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import ArticleViewSet, CommentaireViewSet

router = DefaultRouter()
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'commentaires', CommentaireViewSet, basename='commentaire')

urlpatterns = [
    path('', include(router.urls)),
]