from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_cookie
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count
from datetime import datetime, timedelta
from courses.notifications import envoyer_email_inscription
from .forms import RegisterForm
from courses.models import Cours
from courses.notifications import envoyer_email_inscription
from .security import (
    check_login_attempts,
    record_login_attempt,
    reset_login_attempts,
    sanitize_input,
)

# ============================================================
# PAGES PUBLIQUES
# ============================================================

@cache_page(60 * 15)
@vary_on_cookie
def index(request):
    """Page d'accueil publique avec cache"""
    cours_recents = Cours.objects.filter(est_publie=True).order_by('-created_at')[:6]
    return render(request, 'index.html', {'cours_recents': cours_recents})

@csrf_protect
def register(request):
    """Inscription d'un nouvel utilisateur"""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            profile = user.profile
            profile.role = form.cleaned_data.get('role', 'etudiant')
            profile.matricule = form.cleaned_data.get('matricule')
            profile.phone = form.cleaned_data.get('phone')
            profile.niveau_etude = form.cleaned_data.get('niveau_etude')
            profile.save()
            
            envoyer_email_inscription(user)
            
            login(request, user)
            messages.success(request, '🎉 Inscription réussie ! Bienvenue sur E-Learning !')
            return redirect('core:dashboard')
        else:
            messages.error(request, '❌ Erreur dans le formulaire. Veuillez corriger.')
    else:
        form = RegisterForm()
    
    return render(request, 'register.html', {'form': form})

def login_view(request):
    """Connexion sécurisée"""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip_address = x_forwarded_for.split(',')[0]
    else:
        ip_address = request.META.get('REMOTE_ADDR')
    
    if request.method == 'POST':
        username = sanitize_input(request.POST.get('username', ''))
        password = request.POST.get('password', '')
        
        is_blocked, message = check_login_attempts(username, ip_address)
        if is_blocked:
            messages.error(request, message)
            return render(request, 'login.html')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            reset_login_attempts(username, ip_address)
            record_login_attempt(username, ip_address, request.META.get('HTTP_USER_AGENT', ''), successful=True)
            messages.success(request, '✅ Connexion réussie !')
            return redirect('core:dashboard')
        else:
            from .models import LoginAttempt
            record_login_attempt(username, ip_address, request.META.get('HTTP_USER_AGENT', ''), successful=False)
            remaining = 5 - LoginAttempt.objects.filter(
                username=username,
                ip_address=ip_address,
                successful=False,
                timestamp__gte=datetime.now() - timedelta(minutes=15)
            ).count()
            messages.error(request, f'❌ Identifiants incorrects. ({remaining} tentatives restantes)')
            return render(request, 'login.html')
    
    return render(request, 'login.html')

def logout_view(request):
    """Déconnexion"""
    logout(request)
    messages.info(request, '👋 Vous êtes déconnecté.')
    return redirect('core:index')

# ============================================================
# TABLEAU DE BORD (accessible à tous les utilisateurs connectés)
# ============================================================

@login_required
def dashboard(request):
    """Tableau de bord utilisateur"""
    user = request.user
    cours_crees = Cours.objects.filter(instructeur=user)
    
    from courses.models import Progression
    progressions = Progression.objects.filter(apprenant=user)
    cours_inscrits = []
    for prog in progressions:
        if prog.lecon.cours not in cours_inscrits:
            cours_inscrits.append(prog.lecon.cours)
    
    context = {
        'cours_crees': cours_crees,
        'cours_inscrits': cours_inscrits,
        'progressions': progressions,
    }
    return render(request, 'dashboard.html', context)

# ============================================================
# PROFIL PUBLIC
# ============================================================

@login_required
def public_profile(request, username):
    """Page de profil public d'un utilisateur"""
    profile_user = get_object_or_404(User, username=username)
    user_is_owner = request.user == profile_user
    
    from users.gamification import get_badges, BADGES
    badges_list = []
    for key in get_badges(profile_user):
        if key in BADGES:
            badges_list.append(BADGES[key])
    
    from courses.models import Progression, TentativeQuiz, Cours
    lecons_terminees = Progression.objects.filter(
        apprenant=profile_user, 
        statut='termine'
    ).count()
    
    quiz_passes = TentativeQuiz.objects.filter(apprenant=profile_user).count()
    quiz_reussis = TentativeQuiz.objects.filter(apprenant=profile_user, est_reussi=True).count()
    
    cours_crees = Cours.objects.filter(instructeur=profile_user, est_publie=True)
    
    cours_suivis = []
    if profile_user.profile.role == 'etudiant':
        progressions = Progression.objects.filter(apprenant=profile_user)
        for prog in progressions:
            if prog.lecon.cours not in cours_suivis:
                cours_suivis.append(prog.lecon.cours)
    
    context = {
        'profile_user': profile_user,
        'user_is_owner': user_is_owner,
        'badges_list': badges_list,
        'lecons_terminees': lecons_terminees,
        'quiz_passes': quiz_passes,
        'quiz_reussis': quiz_reussis,
        'cours_crees': cours_crees,
        'cours_suivis': cours_suivis,
        'points': profile_user.profile.points,
        'niveau': profile_user.profile.niveau,
    }
    return render(request, 'core/public_profile.html', context)

# ============================================================
# PAGES STATIQUES
# ============================================================

def apropos(request):
    """Page À propos"""
    return render(request, 'apropos.html')

def contact(request):
    """Page Contact"""
    if request.method == 'POST':
        messages.success(request, '✅ Votre message a été envoyé ! Nous vous répondrons dans les plus brefs délais.')
        return redirect('core:contact')
    
    return render(request, 'contact.html')

# ============================================================
# STATISTIQUES (admin uniquement)
# ============================================================

@staff_member_required
def statistiques(request):
    """Page des statistiques de connexion (admin uniquement)"""
    from .models import ConnexionLog
    
    total_visites = ConnexionLog.objects.count()
    total_utilisateurs = ConnexionLog.objects.values('user').distinct().count()
    
    jours = []
    visites_par_jour = []
    for i in range(7, -1, -1):
        date = datetime.now() - timedelta(days=i)
        jour_str = date.strftime('%d/%m')
        count = ConnexionLog.objects.filter(
            date__year=date.year,
            date__month=date.month,
            date__day=date.day
        ).count()
        jours.append(jour_str)
        visites_par_jour.append(count)
    
    pages_populaires = ConnexionLog.objects.values('page_visited').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    dernieres_connexions = ConnexionLog.objects.all()[:20]
    
    context = {
        'total_visites': total_visites,
        'total_utilisateurs': total_utilisateurs,
        'jours': jours,
        'visites_par_jour': visites_par_jour,
        'pages_populaires': pages_populaires,
        'dernieres_connexions': dernieres_connexions,
    }
    return render(request, 'core/statistiques.html', context)