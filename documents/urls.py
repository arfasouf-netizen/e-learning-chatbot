from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('', views.liste_documents, name='liste'),
    path('importer/', views.importer_document, name='importer'),
    path('<int:pk>/', views.detail_document, name='detail'),
    path('search/', views.search_documents, name='search'),
]