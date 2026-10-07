from django.urls import path
from . import views
from .views_paiement import (
    abonnements_list,
    creer_paiement,
    paiement_succes,
    paiement_annule,
    activer_gratuit,
    paiement_webhook,
    paiement_mobile_money,
    mes_transactions,
    annuler_transaction,
)

app_name = 'users'

urlpatterns = [
    # Profil
    path('profil/', views.profile_view, name='profile'),
    
    # Classement
    path('classement/', views.leaderboard_view, name='leaderboard'),
    
    # Abonnements et paiements Stripe
    path('abonnements/', abonnements_list, name='abonnements'),
    path('paiement/<int:abonnement_id>/', creer_paiement, name='creer_paiement'),
    path('paiement/succes/', paiement_succes, name='paiement_succes'),
    path('paiement/annule/', paiement_annule, name='paiement_annule'),
    path('abonnement/gratuit/<int:abonnement_id>/', activer_gratuit, name='activer_gratuit'),
    
    # Mobile Money
    path('paiement/mobile/<int:abonnement_id>/', paiement_mobile_money, name='paiement_mobile_money'),
    path('mes-transactions/', mes_transactions, name='mes_transactions'),
    path('annuler-transaction/<int:transaction_id>/', annuler_transaction, name='annuler_transaction'),
    
    # Webhook Stripe
    path('webhook/', paiement_webhook, name='paiement_webhook'),
    
    # Notifications push
    path('api/push/subscribe/', views.push_subscribe, name='push_subscribe'),
]