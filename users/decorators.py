from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect
from django.contrib import messages

def teacher_required(view_func):
    """Vérifie que l'utilisateur est un enseignant"""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.profile.role == 'enseignant':
            return view_func(request, *args, **kwargs)
        messages.error(request, "❌ Accès réservé aux enseignants.")
        return redirect('core:dashboard')
    return wrapper

def student_required(view_func):
    """Vérifie que l'utilisateur est un étudiant"""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.profile.role == 'etudiant':
            return view_func(request, *args, **kwargs)
        messages.error(request, "❌ Accès réservé aux étudiants.")
        return redirect('core:dashboard')
    return wrapper

def admin_required(view_func):
    """Vérifie que l'utilisateur est un administrateur"""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        messages.error(request, "❌ Accès réservé aux administrateurs.")
        return redirect('core:dashboard')
    return wrapper