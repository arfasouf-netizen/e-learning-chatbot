from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.liste_notifications, name='liste'),
    path('marquer/<int:notif_id>/', views.marquer_lue, name='marquer_lue'),
    path('marquer-toutes/', views.marquer_toutes_lues, name='marquer_toutes'),
    path('count/', views.count_non_lues, name='count'),
]