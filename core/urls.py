from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('apropos/', views.apropos, name='apropos'),
path('contact/', views.contact, name='contact'),
path('statistiques/', views.statistiques, name='statistiques'),
path('profil/<str:username>/', views.public_profile, name='public_profile'),
]