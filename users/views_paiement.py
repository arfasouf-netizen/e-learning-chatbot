from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from datetime import datetime, timedelta
import stripe
import json

from .models import Abonnement, Paiement

# Configuration Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def abonnements_list(request):
    """Liste des abonnements disponibles"""
    abonnements = Abonnement.objects.all()
    
    # Vérifier si l'utilisateur a un abonnement actif
    profile = request.user.profile
    abonnement_actif = profile.abonnement_actif
    abonnement_fin = profile.abonnement_fin
    
    context = {
        'abonnements': abonnements,
        'abonnement_actif': abonnement_actif,
        'abonnement_fin': abonnement_fin,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
    }
    return render(request, 'users/abonnements.html', context)

@login_required
def activer_gratuit(request, abonnement_id):
    """Activer un abonnement gratuit"""
    abonnement = get_object_or_404(Abonnement, id=abonnement_id, prix=0)
    
    profile = request.user.profile
    profile.abonnement_actif = True
    profile.abonnement_date = datetime.now()
    profile.abonnement_fin = datetime.now() + timedelta(days=abonnement.duree_jours)
    profile.save()
    
    messages.success(request, f"✅ Abonnement {abonnement.nom} activé gratuitement !")
    return redirect('users:abonnements')

@login_required
def creer_paiement(request, abonnement_id):
    """Créer une session de paiement Stripe"""
    abonnement = get_object_or_404(Abonnement, id=abonnement_id)
    
    if abonnement.prix == 0:
        return redirect('users:activer_gratuit', abonnement_id=abonnement.id)
    
    try:
        # Créer une session Stripe
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'xaf',
                    'product_data': {
                        'name': abonnement.nom,
                        'description': abonnement.description or f'Abonnement {abonnement.nom}',
                    },
                    'unit_amount': abonnement.prix * 100,  # Stripe utilise les centimes
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri('/users/paiement/succes/') + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.build_absolute_uri('/users/paiement/annule/'),
            client_reference_id=str(abonnement.id),
            metadata={
                'user_id': request.user.id,
                'abonnement_id': abonnement.id,
            }
        )
        
        # Enregistrer la tentative de paiement
        Paiement.objects.create(
            user=request.user,
            abonnement=abonnement,
            montant=abonnement.prix,
            reference=checkout_session.id,
            statut='en_attente'
        )
        
        # Rediriger vers Stripe
        return redirect(checkout_session.url)
        
    except Exception as e:
        messages.error(request, f"❌ Erreur de paiement : {str(e)}")
        return redirect('users:abonnements')

@login_required
def paiement_succes(request):
    """Page de succès après paiement"""
    session_id = request.GET.get('session_id')
    
    if not session_id:
        messages.error(request, "❌ Session de paiement invalide.")
        return redirect('users:abonnements')
    
    try:
        # Récupérer la session Stripe
        session = stripe.checkout.Session.retrieve(session_id)
        
        # Récupérer le paiement
        paiement = Paiement.objects.get(reference=session_id)
        
        # Mettre à jour le statut
        paiement.statut = 'valide'
        paiement.save()
        
        # Activer l'abonnement
        profile = request.user.profile
        profile.abonnement_actif = True
        profile.abonnement_date = datetime.now()
        profile.abonnement_fin = datetime.now() + timedelta(days=paiement.abonnement.duree_jours)
        profile.save()
        
        messages.success(request, f"✅ Paiement réussi ! Votre abonnement est actif jusqu'au {profile.abonnement_fin.strftime('%d/%m/%Y')}.")
        
    except Exception as e:
        messages.error(request, f"❌ Erreur lors de la validation : {str(e)}")
    
    return redirect('users:abonnements')

@login_required
def paiement_annule(request):
    """Page d'annulation de paiement"""
    messages.info(request, "ℹ️ Paiement annulé. Vous pouvez réessayer quand vous voulez.")
    return redirect('users:abonnements')

@login_required
def paiement_webhook(request):
    """Webhook Stripe pour les paiements (optionnel)"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError:
        return JsonResponse({'error': 'Invalid payload'}, status=400)
    except stripe.error.SignatureVerificationError:
        return JsonResponse({'error': 'Invalid signature'}, status=400)

    # Traiter l'événement
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        # Récupérer le paiement et l'activer
        try:
            paiement = Paiement.objects.get(reference=session['id'])
            paiement.statut = 'valide'
            paiement.save()
            
            user = paiement.user
            profile = user.profile
            profile.abonnement_actif = True
            profile.abonnement_date = datetime.now()
            profile.abonnement_fin = datetime.now() + timedelta(days=paiement.abonnement.duree_jours)
            profile.save()
        except Paiement.DoesNotExist:
            pass

    return JsonResponse({'status': 'success'})

    # ===== MOBILE MONEY =====

@login_required
def paiement_mobile_money(request, abonnement_id):
    """Payer par Mobile Money"""
    abonnement = get_object_or_404(Abonnement, id=abonnement_id)
    
    if request.method == 'POST':
        telephone = request.POST.get('telephone')
        operateur = request.POST.get('operateur')
        
        if not telephone or not operateur:
            messages.error(request, "❌ Veuillez remplir tous les champs.")
            return redirect('users:paiement_mobile_money', abonnement_id=abonnement.id)
        
        # Générer une référence unique
        import uuid
        reference = f"MM-{uuid.uuid4().hex[:8].upper()}"
        
        # Créer la transaction
        from .models import TransactionMobileMoney
        transaction = TransactionMobileMoney.objects.create(
            user=request.user,
            abonnement=abonnement,
            montant=abonnement.prix,
            telephone=telephone,
            operateur=operateur,
            reference=reference,
            statut='en_attente'
        )
        
        messages.info(request, f"""
        📱 Paiement Mobile Money initié !
        
        ➡️ Envoyez {abonnement.prix} FCFA via {operateur} au numéro : **6X XX XX XX XX**
        📝 Référence : **{reference}**
        
        ℹ️ Un administrateur validera votre paiement après réception du transfert.
        """)
        
        return redirect('users:mes_transactions')
    
    context = {
        'abonnement': abonnement,
    }
    return render(request, 'users/paiement_mobile_money.html', context)

@login_required
def mes_transactions(request):
    """Liste des transactions de l'utilisateur"""
    from .models import TransactionMobileMoney
    transactions = TransactionMobileMoney.objects.filter(user=request.user).order_by('-date_creation')
    return render(request, 'users/mes_transactions.html', {'transactions': transactions})

@login_required
def annuler_transaction(request, transaction_id):
    """Annuler une transaction en attente"""
    from .models import TransactionMobileMoney
    transaction = get_object_or_404(TransactionMobileMoney, id=transaction_id, user=request.user)
    
    if transaction.statut == 'en_attente':
        transaction.statut = 'annule'
        transaction.save()
        messages.success(request, "✅ Transaction annulée.")
    else:
        messages.error(request, "❌ Cette transaction ne peut pas être annulée.")
    
    return redirect('users:mes_transactions')