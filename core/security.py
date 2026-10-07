"""
Fonctions de sécurité : nettoyage des entrées, validation, etc.
"""
import re
from datetime import datetime, timedelta
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import LoginAttempt

# ============================================================
# NETTOYAGE DES ENTRÉES
# ============================================================

def sanitize_input(text):
    """Nettoyer une chaîne de caractères (supprimer les caractères dangereux)"""
    if not text:
        return text
    
    # Supprimer les balises HTML
    text = re.sub(r'<[^>]*>', '', text)
    
    # Échapper les caractères spéciaux
    text = text.replace('&', '&amp;')
    text = text.replace('"', '&quot;')
    text = text.replace("'", '&#39;')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    
    return text.strip()

def sanitize_dict(data):
    """Nettoyer toutes les valeurs d'un dictionnaire"""
    if not data:
        return data
    
    cleaned = {}
    for key, value in data.items():
        if isinstance(value, str):
            cleaned[key] = sanitize_input(value)
        else:
            cleaned[key] = value
    return cleaned

# ============================================================
# LIMITATION DES TENTATIVES DE CONNEXION
# ============================================================

def check_login_attempts(username, ip_address, max_attempts=5, block_minutes=15):
    """
    Vérifier si un utilisateur a dépassé le nombre maximum de tentatives
    Retourne (bool, str) : (bloqué, message)
    """
    # Récupérer les tentatives échouées récentes
    time_limit = datetime.now() - timedelta(minutes=block_minutes)
    
    attempts = LoginAttempt.objects.filter(
        username=username,
        ip_address=ip_address,
        successful=False,
        timestamp__gte=time_limit
    ).count()
    
    if attempts >= max_attempts:
        return True, f"❌ Trop de tentatives de connexion. Réessayez dans {block_minutes} minutes."
    
    return False, ""

def record_login_attempt(username, ip_address, user_agent, successful=False):
    """Enregistrer une tentative de connexion"""
    LoginAttempt.objects.create(
        username=username,
        ip_address=ip_address,
        user_agent=user_agent[:255],
        successful=successful
    )
    return True

def reset_login_attempts(username, ip_address):
    """Réinitialiser les tentatives après une connexion réussie"""
    LoginAttempt.objects.filter(
        username=username,
        ip_address=ip_address,
        successful=False
    ).delete()
    return True

# ============================================================
# VALIDATION DES MOTS DE PASSE
# ============================================================

def validate_password_strength(password):
    """Vérifier la force du mot de passe"""
    errors = []
    
    if len(password) < 8:
        errors.append("Le mot de passe doit contenir au moins 8 caractères.")
    
    if not any(c.isupper() for c in password):
        errors.append("Le mot de passe doit contenir au moins une majuscule.")
    
    if not any(c.islower() for c in password):
        errors.append("Le mot de passe doit contenir au moins une minuscule.")
    
    if not any(c.isdigit() for c in password):
        errors.append("Le mot de passe doit contenir au moins un chiffre.")
    
    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        errors.append("Le mot de passe doit contenir au moins un caractère spécial.")
    
    return errors

# ============================================================
# PROTECTION CSRF RENFORCÉE
# ============================================================

def get_csrf_token(request):
    """Récupérer le token CSRF de la session"""
    from django.middleware.csrf import get_token
    return get_token(request)

def validate_csrf_token(request, token):
    """Valider manuellement un token CSRF (pour les appels AJAX)"""
    from django.middleware.csrf import _sanitize_token
    from django.conf import settings
    
    if not token:
        return False
    
    csrf_token = request.META.get('CSRF_COOKIE')
    if not csrf_token:
        return False
    
    return _sanitize_token(token) == _sanitize_token(csrf_token)