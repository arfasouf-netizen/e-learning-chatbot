from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect
from django.contrib import messages

def admin_required(view_func):
    """Vérifie que l'utilisateur est un administrateur (superuser)"""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        messages.error(request, "❌ Accès réservé aux administrateurs.")
        return redirect('core:index')  # Redirige vers l'accueil au lieu du dashboard
    return wrapper

def teacher_required(view_func):
    """Vérifie que l'utilisateur est un enseignant"""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.profile.role == 'enseignant':
            return view_func(request, *args, **kwargs)
        messages.error(request, "❌ Accès réservé aux enseignants.")
        return redirect('core:index')
    return wrapper

def student_required(view_func):
    """Vérifie que l'utilisateur est un étudiant"""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.profile.role == 'etudiant':
            return view_func(request, *args, **kwargs)
        messages.error(request, "❌ Accès réservé aux étudiants.")
        return redirect('core:index')
    return wrapper