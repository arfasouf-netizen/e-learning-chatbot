from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
import stripe
from django.conf import settings
from .models import Abonnement, Paiement
import uuid

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def abonnements_list(request):
    """Liste des abonnements disponibles"""
    abonnements = Abonnement.objects.all()
    user_abonnement = request.user.profile.abonnement_actif
    
    context = {
        'abonnements': abonnements,
        'user_abonnement': user_abonnement,
    }
    return render(request, 'users/abonnements.html', context)

@login_required
def creer_paiement(request, abonnement_id):
    """Créer un paiement pour un abonnement"""
    abonnement = get_object_or_404(Abonnement, id=abonnement_id)
    
    # Créer une session de paiement Stripe
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'xaf',
                    'product_data': {
                        'name': abonnement.nom,
                        'description': abonnement.description,
                    },
                    'unit_amount': abonnement.prix * 100,  # Stripe utilise les centimes
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri('/paiement/succes/') + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.build_absolute_uri('/paiement/annule/'),
            client_reference_id=str(abonnement.id),
        )
        
        # Enregistrer la tentative de paiement
        Paiement.objects.create(
            user=request.user,
            abonnement=abonnement,
            montant=abonnement.prix,
            reference=checkout_session.id,
            statut='en_attente'
        )
        
        return redirect(checkout_session.url)
        
    except Exception as e:
        messages.error(request, f"❌ Erreur de paiement : {str(e)}")
        return redirect('users:abonnements')

@login_required
def paiement_succes(request):
    """Page de succès de paiement"""
    session_id = request.GET.get('session_id')
    
    try:
        session = stripe.checkout.Session.retrieve(session_id)
        paiement = Paiement.objects.get(reference=session_id)
        paiement.statut = 'valide'
        paiement.save()
        
        # Activer l'abonnement pour l'utilisateur
        from datetime import datetime, timedelta
        profile = request.user.profile
        profile.abonnement_actif = True
        profile.abonnement_date = datetime.now()
        profile.abonnement_fin = datetime.now() + timedelta(days=paiement.abonnement.duree_jours)
        profile.save()
        
        messages.success(request, "✅ Paiement réussi ! Votre abonnement est actif.")
        
    except Exception as e:
        messages.error(request, f"❌ Erreur de validation : {str(e)}")
    
    return redirect('core:dashboard')

@login_required
def paiement_annule(request):
    """Page d'annulation de paiement"""
    messages.info(request, "ℹ️ Paiement annulé. Vous pouvez réessayer quand vous voulez.")
    return redirect('users:abonnements')