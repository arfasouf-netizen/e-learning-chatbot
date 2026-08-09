from django.views.decorators.csrf import csrf_protect
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm
from courses.models import Cours
from courses.notifications import envoyer_email_inscription

def index(request):
    """Page d'accueil"""
    cours_recents = Cours.objects.filter(est_publie=True).order_by('-created_at')[:6]
    total_users = User.objects.count()
    total_cours = Cours.objects.count()
    total_lecons = 0
    for c in Cours.objects.all():
        total_lecons += c.lecons.count()
    
    context = {
        'cours_recents': cours_recents,
        'total_users': total_users,
        'total_cours': total_cours,
        'total_lecons': total_lecons,
    }
    return render(request, 'index.html', context)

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
    """Connexion"""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, '✅ Connexion réussie !')
            return redirect('core:dashboard')
        else:
            messages.error(request, '❌ Identifiants incorrects. Veuillez réessayer.')
    
    return render(request, 'login.html')

def logout_view(request):
    """Déconnexion"""
    logout(request)
    messages.info(request, '👋 Vous êtes déconnecté.')
    return redirect('core:index')

@login_required
def dashboard(request):
    """Tableau de bord"""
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